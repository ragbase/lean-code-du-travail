#!/usr/bin/env bash
set -euo pipefail

export PATH="$HOME/.elan/bin:$PATH"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

SKIP_DIFF=0
for arg in "$@"; do
  if [ "$arg" = "--skip-diff" ]; then
    SKIP_DIFF=1
  fi
done

echo "=== [1/6] Building Lean 4 project (CodeDuTravail) ==="
# Memory-safe incremental batching for constrained-RAM sandboxes, then full root `lake build`
python3 - <<'PY'
import pathlib, subprocess, sys

olean_root = pathlib.Path(".lake/build/lib/lean")
todo = []
for p in sorted(
    list(pathlib.Path("CodeDuTravail/Index").glob("*.lean"))
    + list(pathlib.Path("CodeDuTravail/Structure").glob("*.lean"))
    + list(pathlib.Path("CodeDuTravail/Shards").glob("*.lean"))
):
    if not (olean_root / p.with_suffix(".olean")).exists():
        todo.append(".".join(p.with_suffix("").parts))
if todo:
    print(f"Building {len(todo)} uncached modules sequentially (RAM-safe)...")
    for m in todo:
        subprocess.run(["lake", "build", m], check=True)
PY
lake build

echo "=== [2/6] Scanning all Lean files (outside comments/strings) for forbidden constructs ==="
python3 - <<'PY'
import pathlib, re, sys

lean_files = sorted([pathlib.Path("CodeDuTravail.lean")] + list(pathlib.Path("CodeDuTravail").rglob("*.lean")))
bad = []
forbidden = (
    "sorry",
    "admit",
    "native_decide",
    "unsafe",
    "axiom",
    "implemented_by",
    "extern",
    "opaque",
    "debug",
    "csimp",
    "macro",
    "elab",
    "notation",
    "run_cmd",
)
for p in lean_files:
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(r"/-.*?-/", "", txt, flags=re.S)
    txt = re.sub(r"--[^\n]*", "", txt)
    txt = re.sub(r"\"(?:\\.|[^\"\\])*\"", "\"\"", txt)
    for kw in forbidden:
        for m in re.finditer(rf"\b{kw}\b", txt):
            line = txt[:m.start()].count("\n") + 1
            bad.append(f"{p}:{line}: {kw}")
if bad:
    print("FORBIDDEN CONSTRUCTS FOUND:")
    print("\n".join(bad[:40]))
    sys.exit(1)
print(f"OK: Scanned {len(lean_files)} Lean files — zero forbidden constructs ({', '.join(forbidden)}).")
PY

echo "=== [3/6] Whole-environment axiom audit (all CodeDuTravail modules, incl. _private.*) ==="
lake env lean --stdin <<'LEAN'
import Lean
import CodeDuTravail
open Lean Elab Command

def auditWholeEnv : CommandElabM Unit := do
  let env ← getEnv
  let mut nThm : Nat := 0
  let mut nClean : Nat := 0
  let mut nStd : Nat := 0
  let mut nDef : Nat := 0
  let mut bad : Array String := #[]
  let stdAx : List Name := [``propext, ``Classical.choice, ``Quot.sound]
  let modNames := env.header.moduleNames
  for (name, ci) in env.constants.toList do
    let isProjectMod := match env.getModuleIdxFor? name with
      | some idx =>
        if h : idx.toNat < modNames.size then
          (`CodeDuTravail).isPrefixOf modNames[idx.toNat]
        else false
      | none =>
        (`CodeDuTravail).isPrefixOf name || (`_private.CodeDuTravail).isPrefixOf name
    if isProjectMod then
      match ci with
      | .axiomInfo _ =>
        bad := bad.push s!"CUSTOM_AXIOM:{name}"
      | .opaqueInfo _ =>
        bad := bad.push s!"OPAQUE_DECL:{name}"
      | .thmInfo _ =>
        nThm := nThm + 1
        let axs ← liftCoreM <| Lean.collectAxioms name
        let nonStd := axs.filter (fun a => !stdAx.contains a)
        if axs.isEmpty then
          nClean := nClean + 1
        else if nonStd.isEmpty then
          nStd := nStd + 1
        else
          for a in nonStd do
            bad := bad.push s!"THM_BAD_AX:{name}:{a}"
      | .defnInfo _ =>
        nDef := nDef + 1
        let axs ← liftCoreM <| Lean.collectAxioms name
        let nonStd := axs.filter (fun a => !stdAx.contains a)
        for a in nonStd do
          bad := bad.push s!"DEF_BAD_AX:{name}:{a}"
      | _ => pure ()
  if !bad.isEmpty then
    throwError "AXIOM AUDIT FAILED ({bad.size} issues): {bad.toList.take 20}"
  if nThm == 0 then
    throwError "AXIOM AUDIT FAILED: 0 theorems found!"
  IO.println s!"OK: Whole-env audit checked {nThm} theorems (incl. _private.*) and {nDef} defs across all CodeDuTravail modules: {nClean} zero-axiom, {nStd} standard-axioms-only, 0 disallowed."

#eval auditWholeEnv
LEAN

echo "=== [4/6] Mutation test (forged fault row & mutated targetNum must be rejected by Lean) ==="
python3 - <<'PY'
import pathlib, re, subprocess, sys

shard_path = pathlib.Path("CodeDuTravail/Shards/Ancienne.lean")
orig = shard_path.read_text(encoding="utf-8")

# Control: the unchanged shard must pass the same way, so that a rejection below is due to the mutation.
p0 = subprocess.run(["lake", "env", "lean", "--stdin"], input=orig, text=True, capture_output=True)
if p0.returncode != 0:
    print("ERROR: control run of the unchanged shard failed:", (p0.stdout + p0.stderr)[-2000:])
    sys.exit(1)
print("OK: Control run of the unchanged shard passes.")

# Mutation 1: Forge an extra fault row into expectedR1
mut1 = re.sub(
    r"def expectedR1 : List Ref := \[",
    'def expectedR1 : List Ref := [\n  { sourceNum := "L9999-9", sourceId := "LEGIARTI000000000000", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335566653893945, targetCompactKey := 335566653893945, targetNum := "L1234-9", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },',
    orig,
    count=1,
)
assert mut1 != orig, "Mutation 1 did not apply"
p1 = subprocess.run(["lake", "env", "lean", "--stdin"], input=mut1, text=True, capture_output=True)
if p1.returncode == 0:
    print("ERROR: Mutation 1 (forged expectedR1 row) unexpectedly PASSED Lean!")
    sys.exit(1)
print("OK: Mutation 1 (forged fault row in expectedR1) REJECTED by Lean.")

# Mutation 2: Corrupt targetNum string without updating targetStemKey -> keys_match_text MUST fail
m_tnum = re.search(r'targetNum := "([^"]+)"', orig)
assert m_tnum, "Could not find targetNum in shard"
mut2 = orig[:m_tnum.start()] + 'targetNum := "L9999-999"' + orig[m_tnum.end():]
p2 = subprocess.run(["lake", "env", "lean", "--stdin"], input=mut2, text=True, capture_output=True)
if p2.returncode == 0:
    print("ERROR: Mutation 2 (corrupted targetNum string) unexpectedly PASSED Lean!")
    sys.exit(1)
print("OK: Mutation 2 (mutated targetNum without matching key) REJECTED by Lean.")
PY

echo "=== [5/6] Comparing results/faults.csv 1-to-1 against Lean expected* lists ==="
if [ -f results/faults.csv ]; then
python3 - <<'PY'
import csv, pathlib, re, sys
from collections import Counter

# Parse expected* lists from all CodeDuTravail/Shards/*.lean
STATUS_MAP = {
    "expectedR0": "R0_not_yet_in_force",
    "expectedR1": "R1_missing",
    "expectedR1Typo": "R1_typography",
    "expectedR2": "R2_repealed",
    "expectedR3Level": "R3_wrong_level",
    "expectedR3Code": "R3_wrong_code",
    "expectedR3Ambig": "R3_ambiguous_code",
}
REF_RE = re.compile(
    r'sourceNum := "([^"]+)", sourceId := "([^"]+)", targetCodeIdx := (\d+), .*?targetNum := "([^"]+)", refSource := RefSource\.(text|liens|both)'
)
RS_MAP = {"text": "text", "liens": "LIENS", "both": "both"}

# Read codeTable from Provenance.lean
prov_txt = pathlib.Path("CodeDuTravail/Provenance.lean").read_text(encoding="utf-8")
idx_to_cid = {}
for m in re.finditer(r'\((\d+),\s*"([^"]+)",\s*"([^"]+)"\)', prov_txt):
    idx_to_cid[int(m.group(1))] = m.group(2)

lean_refs = Counter()
for p in sorted(pathlib.Path("CodeDuTravail/Shards").glob("*.lean")):
    txt = p.read_text(encoding="utf-8")
    for var_name, kind in STATUS_MAP.items():
        m_blk = re.search(rf"def {var_name} : List Ref := \[\n(.*?)\n\]", txt, flags=re.S)
        if not m_blk:
            continue
        for rm in REF_RE.finditer(m_blk.group(1)):
            snum, sid, cidx_s, tnum, rs = rm.groups()
            cid = idx_to_cid[int(cidx_s)]
            lean_refs[(kind, snum, sid, cid, tnum, RS_MAP[rs])] += 1

# Parse expectedD1 from Decrees.lean
dec_txt = pathlib.Path("CodeDuTravail/Decrees.lean").read_text(encoding="utf-8")
m_d1 = re.search(r"def expectedD1 : List DecreeCall := \[\n(.*?)\n\]", dec_txt, flags=re.S)
lean_d1 = Counter()
if m_d1:
    for dm in re.finditer(r'sourceNum := "([^"]+)", sourceId := "([^"]+)"', m_d1.group(1)):
        lean_d1[(dm.group(1), dm.group(2))] += 1

# Read results/faults.csv
csv_refs = Counter()
csv_d1 = Counter()
csv_n1 = 0
with open("results/faults.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["family"] == "reference":
            key = (row["kind"], row["source_article_num"], row["source_legiarti"], row["target_code_id"], row["target_num"], row["ref_source"])
            csv_refs[key] += 1
        elif row["family"] == "decree_coherence":
            csv_d1[(row["source_article_num"], row["source_legiarti"])] += 1
        elif row["family"] == "numbering":
            csv_n1 += 1

if lean_refs != csv_refs:
    only_lean = lean_refs - csv_refs
    only_csv = csv_refs - lean_refs
    print(f"ERROR: Reference faults mismatch! Lean={sum(lean_refs.values())} vs CSV={sum(csv_refs.values())}")
    print("  Only in Lean:", list(only_lean.items())[:10])
    print("  Only in CSV: ", list(only_csv.items())[:10])
    sys.exit(1)

if lean_d1 != csv_d1:
    print(f"ERROR: D1 mismatch! Lean={sum(lean_d1.values())} vs CSV={sum(csv_d1.values())}")
    sys.exit(1)

if csv_n1 != 0:
    print(f"ERROR: Expected N1=0 matching Structure.lean, got CSV N1={csv_n1}")
    sys.exit(1)

print(f"OK: results/faults.csv matches Lean 1-to-1 ({sum(lean_refs.values())} reference faults, {sum(lean_d1.values())} D1 candidates, 0 N1 duplicates).")
PY
else
  echo "SKIP: results/faults.csv not found yet."
fi

echo "=== [6/6] Regeneration & git diff reproducibility check ==="
if [ "$SKIP_DIFF" -eq 1 ]; then
  echo "SKIP (--skip-diff): skipping regeneration diff check."
else
  python3 tools/analyze.py >/dev/null
  python3 tools/generate_lean.py >/dev/null
  python3 tools/export_results.py >/dev/null
  if ! git diff --quiet -- CodeDuTravail CodeDuTravail.lean results/faults.csv results/faults.json results/counts.json; then
    echo "ERROR: Regenerated Lean or results files differ from committed files!"
    git diff --stat -- CodeDuTravail CodeDuTravail.lean results/faults.csv results/faults.json results/counts.json
    exit 1
  fi
  echo "OK: Full regeneration produced zero diff on CodeDuTravail/, CodeDuTravail.lean, and results/{faults.csv,faults.json,counts.json}."
fi
