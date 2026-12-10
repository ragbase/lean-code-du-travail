/-
  CodeDuTravail.Kernel
  Pure Lean 4 core (no Mathlib, no sorry, no admit, no native_decide, no unsafe, no custom axioms).

  Provides:
  1. Pure-Lean UTF-8 string encoding (`encStr`), prefix/stem parser (`splitNum`), typography normalizer
     (`compactStr`), and key packers (`makeCodeKey`, `makeStemKey`, `makeCompactKey`) with hand-proved
     injectivity theorems (`makeCodeKey_injective`, `makeStemKey_injective`, `makeCompactKey_injective`).
  2. `NatTree`: balanced binary search tree of `Nat`-encoded keys with O(log N) kernel lookup
     via native GMP `Nat.beq` / `Nat.blt` and hand-proved BST soundness (`not_mem_of_isBST_contains_false`).
  3. `Bucket16` & `Bucket256`: 256-way partitioned index (`16 × 16`) keyed by `bucket256 k`
     with hand-proved partition soundness (`Bucket256.not_mem_of_contains_false`) and CDT key counter (`countCode0`).
  4. `Ref`, `RefStatus`, `refKeysConsistent`, `classifyRef`, `resolves`, and propositional soundness
     `not_mem_liveIdx_of_unresolved` wiring `Bucket256.Valid` into every shard's end theorems.
  5. `LiveArticle`, date-based `inForceAt`, `isSortedByKey`, `findAdjacentDuplicates`, `adj_dup_complete`,
     and `no_dups_of_adj_empty` backing N1 duplicate-numbering verification and CDT live-list soundness.
  6. `DecreeCall` for D1 chapter-prefix absence verification.
-/

namespace CodeDuTravail

/-! ### String Encoding, Normalization, and Injective Key Packing -/

/-- Prefix tag of a normalized French statutory article number (0..5 < 8). -/
def pfxBare : Nat := 0
def pfxL    : Nat := 1
def pfxR    : Nat := 2
def pfxD    : Nat := 3
def pfxA    : Nat := 4
def pfxLO   : Nat := 5

/-- Pure-Lean UTF-8 byte encoding of a single Unicode scalar value (matches Python `str.encode("utf-8")`). -/
def encodeUtf8Char (n : Nat) : List Nat :=
  if n < 0x80 then [n]
  else if n < 0x800 then [0xC0 + n / 64, 0x80 + n % 64]
  else if n < 0x10000 then [0xE0 + n / 4096, 0x80 + (n / 64) % 64, 0x80 + n % 64]
  else [0xF0 + n / 262144, 0x80 + (n / 4096) % 64, 0x80 + (n / 64) % 64, 0x80 + n % 64]

def encBytes (acc : Nat) : List Nat → Nat
  | [] => acc
  | b :: bs => encBytes (acc * 256 + b) bs

def encChars (acc : Nat) : List Char → Nat
  | [] => acc
  | c :: cs => encChars (encBytes acc (encodeUtf8Char c.val.toNat)) cs

/-- Strictly injective UTF-8 string-to-`Nat` encoding with leading sentinel `1`
    (identical to Python `enc_utf8`). -/
def encStr (s : String) : Nat :=
  encChars 1 s.toList

def isAsciiDigit (c : Char) : Bool :=
  '0' ≤ c && c ≤ '9'

/-- Parse a normalized French article number into `(prefixTag, stem)` inside Lean. -/
def splitNum (s : String) : Nat × String :=
  match s.toList with
  | 'L' :: 'O' :: d :: rest =>
    if isAsciiDigit d then (pfxLO, String.ofList (d :: rest)) else (pfxBare, s)
  | 'L' :: d :: rest =>
    if isAsciiDigit d then (pfxL, String.ofList (d :: rest)) else (pfxBare, s)
  | 'R' :: d :: rest =>
    if isAsciiDigit d then (pfxR, String.ofList (d :: rest)) else (pfxBare, s)
  | 'D' :: d :: rest =>
    if isAsciiDigit d then (pfxD, String.ofList (d :: rest)) else (pfxBare, s)
  | 'A' :: d :: rest =>
    if isAsciiDigit d then (pfxA, String.ofList (d :: rest)) else (pfxBare, s)
  | _ => (pfxBare, s)

def asciiUpper (c : Char) : Char :=
  if 'a' ≤ c && c ≤ 'z' then Char.ofNat (c.val.toNat - 32) else c

/-- Strip hyphens, spaces, and dots and ASCII-uppercase for `R1_typography` lookup
    (matches Python `compact_num`). -/
def compactStr (s : String) : String :=
  String.ofList ((s.toList.filter (fun c => c != '-' && c != ' ' && c != '.')).map asciiUpper)

/-- Pure kernel-reducible check for annex labels (`Annexe...`). -/
def isAnnexNum (s : String) : Bool :=
  match s.toList with
  | 'A' :: 'n' :: 'n' :: 'e' :: 'x' :: 'e' :: _ => true
  | _ => false

/-- True iff `s` has pre-2008 3-digit prefixed form `^[LRD][0-9]{3}-...`. -/
def isThreeDigitPrefixed (s : String) : Bool :=
  match s.toList with
  | p :: d1 :: d2 :: d3 :: '-' :: _ =>
    (p == 'L' || p == 'R' || p == 'D') &&
    isAsciiDigit d1 && isAsciiDigit d2 && isAsciiDigit d3
  | _ => false

/-- Extract `(prefixChar, 4-digit chapter, rest after '-')` for 4-digit `[LRD]\d{4}-...` numbers. -/
def splitFourDigitChapter (s : String) : Option (Char × List Char × List Char) :=
  match s.toList with
  | p :: d1 :: d2 :: d3 :: d4 :: '-' :: rest =>
    if (p == 'L' || p == 'R' || p == 'D') &&
       isAsciiDigit d1 && isAsciiDigit d2 && isAsciiDigit d3 && isAsciiDigit d4 &&
       !rest.isEmpty then
      some (p, [d1, d2, d3, d4], rest)
    else
      none
  | _ => none

def charDiffCount : List Char → List Char → Nat
  | [], [] => 0
  | a :: xs, b :: ys => (if a == b then 0 else 1) + charDiffCount xs ys
  | _, _ => 99

/-- Injectively pack `(codeIdx < 256, pfx < 8, stemKey)` into one `Nat` key. -/
def makeCodeKey (codeIdx pfx stemKey : Nat) : Nat :=
  (stemKey * 256 + codeIdx) * 8 + pfx

/-- Injectively pack `(pfx < 8, stemKey)` (code-independent) into one `Nat` key for wrong-code lookup. -/
def makeStemKey (pfx stemKey : Nat) : Nat :=
  stemKey * 8 + pfx

/-- Injectively pack `(codeIdx < 256, compactKey)` into one `Nat` key for `R1_typography` lookup. -/
def makeCompactKey (codeIdx compactKey : Nat) : Nat :=
  compactKey * 256 + codeIdx

/-- Extract `codeIdx` from a packed `makeCodeKey`. -/
def codeIdxOfKey (k : Nat) : Nat :=
  (k / 8) % 256

theorem makeCodeKey_injective
    {c1 c2 p1 p2 s1 s2 : Nat}
    (hc1 : c1 < 256) (hc2 : c2 < 256)
    (hp1 : p1 < 8) (hp2 : p2 < 8)
    (h : makeCodeKey c1 p1 s1 = makeCodeKey c2 p2 s2) :
    c1 = c2 ∧ p1 = p2 ∧ s1 = s2 := by
  unfold makeCodeKey at h
  omega

theorem makeStemKey_injective
    {p1 p2 s1 s2 : Nat}
    (hp1 : p1 < 8) (hp2 : p2 < 8)
    (h : makeStemKey p1 s1 = makeStemKey p2 s2) :
    p1 = p2 ∧ s1 = s2 := by
  unfold makeStemKey at h
  omega

theorem makeCompactKey_injective
    {c1 c2 k1 k2 : Nat}
    (hc1 : c1 < 256) (hc2 : c2 < 256)
    (h : makeCompactKey c1 k1 = makeCompactKey c2 k2) :
    c1 = c2 ∧ k1 = k2 := by
  unfold makeCompactKey at h
  omega

theorem codeIdxOfKey_makeCodeKey {c p s : Nat} (hc : c < 256) (hp : p < 8) :
    codeIdxOfKey (makeCodeKey c p s) = c := by
  unfold codeIdxOfKey makeCodeKey
  omega

/-- Deterministic 256-bucket hash function over `Nat` keys (uniform modulo prime 65521). -/
def bucket256 (k : Nat) : Nat :=
  (((k % 65521) * 37) + ((k / 65521) % 65521)) % 256

/-! ### Balanced BST (`NatTree`) and 256-Bucket Partitioned Index (`Bucket256`) -/

/-- Balanced binary search tree of `Nat` keys. -/
inductive NatTree where
  | empty : NatTree
  | node : Nat → NatTree → NatTree → NatTree
  deriving Repr, DecidableEq, BEq

namespace NatTree

def size : NatTree → Nat
  | .empty => 0
  | .node _ l r => 1 + l.size + r.size

/-- Count keys in this tree whose `codeIdxOfKey` is 0 (Code du travail). -/
def countCode0 : NatTree → Nat
  | .empty => 0
  | .node v l r => (if Nat.beq (codeIdxOfKey v) 0 then 1 else 0) + l.countCode0 + r.countCode0

def contains (k : Nat) : NatTree → Bool
  | .empty => false
  | .node v l r =>
    if Nat.beq k v then true
    else if Nat.blt k v then l.contains k
    else r.contains k

inductive Mem (k : Nat) : NatTree → Prop where
  | here {v l r} : k = v → Mem k (.node v l r)
  | left {v l r} : Mem k l → Mem k (.node v l r)
  | right {v l r} : Mem k r → Mem k (.node v l r)

def checkLo (lo : Option Nat) (v : Nat) : Bool :=
  match lo with
  | none => true
  | some a => Nat.blt a v

def checkHi (hi : Option Nat) (v : Nat) : Bool :=
  match hi with
  | none => true
  | some b => Nat.blt v b

def isBoundedBST (lo hi : Option Nat) : NatTree → Bool
  | .empty => true
  | .node v l r =>
    checkLo lo v && checkHi hi v &&
    l.isBoundedBST lo (some v) &&
    r.isBoundedBST (some v) hi

def isBST (t : NatTree) : Bool :=
  t.isBoundedBST none none

def allInBucket256 (m : Nat) : NatTree → Bool
  | .empty => true
  | .node v l r => Nat.beq (bucket256 v) m && l.allInBucket256 m && r.allInBucket256 m

private theorem checkLo_trans {lo : Option Nat} {a b : Nat}
    (hlo : checkLo lo a = true) (hab : a < b) : checkLo lo b = true := by
  cases lo with
  | none => rfl
  | some x =>
    simp only [checkLo, Nat.blt_eq] at hlo ⊢
    exact Nat.lt_trans hlo hab

private theorem checkHi_trans {hi : Option Nat} {a b : Nat}
    (hhi : checkHi hi b = true) (hab : a < b) : checkHi hi a = true := by
  cases hi with
  | none => rfl
  | some y =>
    simp only [checkHi, Nat.blt_eq] at hhi ⊢
    exact Nat.lt_trans hab hhi

theorem mem_bounds {t : NatTree} {lo hi : Option Nat} {k : Nat}
    (hbst : t.isBoundedBST lo hi = true) (hmem : Mem k t) :
    checkLo lo k = true ∧ checkHi hi k = true := by
  induction t generalizing lo hi with
  | empty => cases hmem
  | node v l r ihl ihr =>
    simp only [isBoundedBST, Bool.and_eq_true] at hbst
    rcases hbst with ⟨⟨⟨hlo, hhi⟩, hl⟩, hr⟩
    cases hmem with
    | here heq =>
      subst heq
      exact ⟨hlo, hhi⟩
    | left hml =>
      have ⟨hklo, hkv⟩ := ihl hl hml
      simp only [checkHi, Nat.blt_eq] at hkv
      exact ⟨hklo, checkHi_trans hhi hkv⟩
    | right hmr =>
      have ⟨hvk, hkhi⟩ := ihr hr hmr
      simp only [checkLo, Nat.blt_eq] at hvk
      exact ⟨checkLo_trans hlo hvk, hkhi⟩

theorem not_mem_of_contains_false {t : NatTree} {lo hi : Option Nat} {k : Nat}
    (hbst : t.isBoundedBST lo hi = true) (hfalse : t.contains k = false) :
    ¬ Mem k t := by
  intro hmem
  induction t generalizing lo hi with
  | empty => cases hmem
  | node v l r ihl ihr =>
    simp only [isBoundedBST, Bool.and_eq_true] at hbst
    rcases hbst with ⟨⟨⟨_, _⟩, hl⟩, hr⟩
    simp only [contains] at hfalse
    split at hfalse
    · cases hfalse
    · next hne =>
      split at hfalse
      · next hlt =>
        simp only [Nat.blt_eq] at hlt
        cases hmem with
        | here heq =>
          subst heq
          simp at hne
        | left hml => exact ihl hl hfalse hml
        | right hmr =>
          have ⟨hvk, _⟩ := mem_bounds hr hmr
          simp only [checkLo, Nat.blt_eq] at hvk
          exact Nat.lt_irrefl k (Nat.lt_trans hlt hvk)
      · next hnlt =>
        simp only [Nat.blt_eq] at hnlt
        cases hmem with
        | here heq =>
          subst heq
          simp at hne
        | left hml =>
          have ⟨_, hkv⟩ := mem_bounds hl hml
          simp only [checkHi, Nat.blt_eq] at hkv
          exact hnlt hkv
        | right hmr => exact ihr hr hfalse hmr

theorem not_mem_of_isBST_contains_false {t : NatTree} {k : Nat}
    (hbst : t.isBST = true) (hfalse : t.contains k = false) :
    ¬ Mem k t :=
  not_mem_of_contains_false hbst hfalse

theorem not_mem_of_bucket256_ne {t : NatTree} {m k : Nat}
    (hmod : t.allInBucket256 m = true) (hne : bucket256 k ≠ m) :
    ¬ Mem k t := by
  intro hmem
  induction t with
  | empty => cases hmem
  | node v l r ihl ihr =>
    simp only [allInBucket256, Bool.and_eq_true, Nat.beq_eq] at hmod
    rcases hmod with ⟨⟨hv, hl⟩, hr⟩
    cases hmem with
    | here heq => exact hne (heq ▸ hv)
    | left hml => exact ihl hl hml
    | right hmr => exact ihr hr hmr

theorem mem_of_contains_true {t : NatTree} {k : Nat}
    (htrue : t.contains k = true) : Mem k t := by
  induction t with
  | empty => cases htrue
  | node v l r ihl ihr =>
    simp only [contains] at htrue
    split at htrue
    · next heq =>
      simp only [Nat.beq_eq] at heq
      exact Mem.here heq
    · split at htrue
      · exact Mem.left (ihl htrue)
      · exact Mem.right (ihr htrue)

end NatTree

/-- Fixed 16-way container. -/
structure Bucket16 (α : Type) where
  b0  : α
  b1  : α
  b2  : α
  b3  : α
  b4  : α
  b5  : α
  b6  : α
  b7  : α
  b8  : α
  b9  : α
  b10 : α
  b11 : α
  b12 : α
  b13 : α
  b14 : α
  b15 : α

namespace Bucket16

def get {α : Type} (s : Bucket16 α) (m : Nat) : α :=
  match m with
  | 0  => s.b0  | 1  => s.b1  | 2  => s.b2  | 3  => s.b3
  | 4  => s.b4  | 5  => s.b5  | 6  => s.b6  | 7  => s.b7
  | 8  => s.b8  | 9  => s.b9  | 10 => s.b10 | 11 => s.b11
  | 12 => s.b12 | 13 => s.b13 | 14 => s.b14 | _  => s.b15

def groupSize (g : Bucket16 NatTree) : Nat :=
  g.b0.size + g.b1.size + g.b2.size + g.b3.size +
  g.b4.size + g.b5.size + g.b6.size + g.b7.size +
  g.b8.size + g.b9.size + g.b10.size + g.b11.size +
  g.b12.size + g.b13.size + g.b14.size + g.b15.size

def groupCountCode0 (g : Bucket16 NatTree) : Nat :=
  g.b0.countCode0 + g.b1.countCode0 + g.b2.countCode0 + g.b3.countCode0 +
  g.b4.countCode0 + g.b5.countCode0 + g.b6.countCode0 + g.b7.countCode0 +
  g.b8.countCode0 + g.b9.countCode0 + g.b10.countCode0 + g.b11.countCode0 +
  g.b12.countCode0 + g.b13.countCode0 + g.b14.countCode0 + g.b15.countCode0

/-- Boolean check that all 16 trees in group `gIdx` (buckets `gIdx*16 .. gIdx*16+15`)
    are strict BSTs and contain only keys belonging to their bucket. -/
def groupValidBool (gIdx : Nat) (g : Bucket16 NatTree) : Bool :=
  let base := gIdx * 16
  (g.b0.isBST  && g.b0.allInBucket256  (base + 0))  &&
  (g.b1.isBST  && g.b1.allInBucket256  (base + 1))  &&
  (g.b2.isBST  && g.b2.allInBucket256  (base + 2))  &&
  (g.b3.isBST  && g.b3.allInBucket256  (base + 3))  &&
  (g.b4.isBST  && g.b4.allInBucket256  (base + 4))  &&
  (g.b5.isBST  && g.b5.allInBucket256  (base + 5))  &&
  (g.b6.isBST  && g.b6.allInBucket256  (base + 6))  &&
  (g.b7.isBST  && g.b7.allInBucket256  (base + 7))  &&
  (g.b8.isBST  && g.b8.allInBucket256  (base + 8))  &&
  (g.b9.isBST  && g.b9.allInBucket256  (base + 9))  &&
  (g.b10.isBST && g.b10.allInBucket256 (base + 10)) &&
  (g.b11.isBST && g.b11.allInBucket256 (base + 11)) &&
  (g.b12.isBST && g.b12.allInBucket256 (base + 12)) &&
  (g.b13.isBST && g.b13.allInBucket256 (base + 13)) &&
  (g.b14.isBST && g.b14.allInBucket256 (base + 14)) &&
  (g.b15.isBST && g.b15.allInBucket256 (base + 15))

end Bucket16

/-- 256-bucket `NatTree` index (`16 × 16`) with O(log(N/256)) kernel lookup. -/
abbrev Bucket256 := Bucket16 (Bucket16 NatTree)

namespace Bucket256

def getBucket (s : Bucket256) (m : Nat) : NatTree :=
  (s.get (m / 16)).get (m % 16)

def contains (s : Bucket256) (k : Nat) : Bool :=
  (s.getBucket (bucket256 k)).contains k

def size (s : Bucket256) : Nat :=
  s.b0.groupSize + s.b1.groupSize + s.b2.groupSize + s.b3.groupSize +
  s.b4.groupSize + s.b5.groupSize + s.b6.groupSize + s.b7.groupSize +
  s.b8.groupSize + s.b9.groupSize + s.b10.groupSize + s.b11.groupSize +
  s.b12.groupSize + s.b13.groupSize + s.b14.groupSize + s.b15.groupSize

def countCode0 (s : Bucket256) : Nat :=
  s.b0.groupCountCode0 + s.b1.groupCountCode0 + s.b2.groupCountCode0 + s.b3.groupCountCode0 +
  s.b4.groupCountCode0 + s.b5.groupCountCode0 + s.b6.groupCountCode0 + s.b7.groupCountCode0 +
  s.b8.groupCountCode0 + s.b9.groupCountCode0 + s.b10.groupCountCode0 + s.b11.groupCountCode0 +
  s.b12.groupCountCode0 + s.b13.groupCountCode0 + s.b14.groupCountCode0 + s.b15.groupCountCode0

/-- Propositional membership across all 256 buckets. -/
def Mem (k : Nat) (s : Bucket256) : Prop :=
  ∃ m : Nat, m < 256 ∧ NatTree.Mem k (s.getBucket m)

/-- All 256 buckets are strict BSTs and contain only keys belonging to their bucket. -/
def Valid (s : Bucket256) : Prop :=
  ∀ m : Nat, m < 256 → (s.getBucket m).isBST = true ∧ (s.getBucket m).allInBucket256 m = true

theorem not_mem_of_contains_false {s : Bucket256} {k : Nat}
    (hval : s.Valid) (hfalse : s.contains k = false) :
    ¬ s.Mem k := by
  intro ⟨m, hm, hmem⟩
  have ⟨hbst, hmod⟩ := hval m hm
  by_cases hbm : bucket256 k = m
  · have hfalse' : (s.getBucket m).contains k = false := by
      simpa [contains, hbm] using hfalse
    exact NatTree.not_mem_of_isBST_contains_false hbst hfalse' hmem
  · exact NatTree.not_mem_of_bucket256_ne hmod hbm hmem

theorem mem_of_contains_true {s : Bucket256} {k : Nat}
    (htrue : s.contains k = true) : s.Mem k := by
  refine ⟨bucket256 k, ?_, NatTree.mem_of_contains_true htrue⟩
  exact Nat.mod_lt _ (by decide)

private theorem groupValid_of_bool {gIdx : Nat} {g : Bucket16 NatTree}
    (h : g.groupValidBool gIdx = true) :
    ∀ r : Nat, r < 16 →
      (g.get r).isBST = true ∧ (g.get r).allInBucket256 (gIdx * 16 + r) = true := by
  simp only [Bucket16.groupValidBool, Bool.and_eq_true] at h
  rcases h with ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨h0, h1⟩, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩, h8⟩, h9⟩, h10⟩, h11⟩, h12⟩, h13⟩, h14⟩, h15⟩
  intro r hr
  match r with
  | 0  => exact h0  | 1  => exact h1  | 2  => exact h2  | 3  => exact h3
  | 4  => exact h4  | 5  => exact h5  | 6  => exact h6  | 7  => exact h7
  | 8  => exact h8  | 9  => exact h9  | 10 => exact h10 | 11 => exact h11
  | 12 => exact h12 | 13 => exact h13 | 14 => exact h14 | 15 => exact h15
  | _ + 16 => omega

/-- Lift the 16 per-group boolean validations into full propositional `Bucket256.Valid`. -/
theorem valid_of_groups (s : Bucket256)
    (h0  : s.b0.groupValidBool 0   = true) (h1  : s.b1.groupValidBool 1   = true)
    (h2  : s.b2.groupValidBool 2   = true) (h3  : s.b3.groupValidBool 3   = true)
    (h4  : s.b4.groupValidBool 4   = true) (h5  : s.b5.groupValidBool 5   = true)
    (h6  : s.b6.groupValidBool 6   = true) (h7  : s.b7.groupValidBool 7   = true)
    (h8  : s.b8.groupValidBool 8   = true) (h9  : s.b9.groupValidBool 9   = true)
    (h10 : s.b10.groupValidBool 10 = true) (h11 : s.b11.groupValidBool 11 = true)
    (h12 : s.b12.groupValidBool 12 = true) (h13 : s.b13.groupValidBool 13 = true)
    (h14 : s.b14.groupValidBool 14 = true) (h15 : s.b15.groupValidBool 15 = true) :
    s.Valid := by
  intro m hm
  have hmod : m % 16 < 16 := Nat.mod_lt m (by decide)
  have hdiv : m / 16 < 16 := by omega
  have hrecon : m / 16 * 16 + m % 16 = m := by omega
  unfold getBucket
  have step : ∀ gIdx : Nat, gIdx = m / 16 → gIdx < 16 →
      ((s.get gIdx).get (m % 16)).isBST = true ∧
      ((s.get gIdx).get (m % 16)).allInBucket256 (gIdx * 16 + m % 16) = true := by
    intro gIdx _ hg
    match gIdx with
    | 0  => exact groupValid_of_bool h0  (m % 16) hmod
    | 1  => exact groupValid_of_bool h1  (m % 16) hmod
    | 2  => exact groupValid_of_bool h2  (m % 16) hmod
    | 3  => exact groupValid_of_bool h3  (m % 16) hmod
    | 4  => exact groupValid_of_bool h4  (m % 16) hmod
    | 5  => exact groupValid_of_bool h5  (m % 16) hmod
    | 6  => exact groupValid_of_bool h6  (m % 16) hmod
    | 7  => exact groupValid_of_bool h7  (m % 16) hmod
    | 8  => exact groupValid_of_bool h8  (m % 16) hmod
    | 9  => exact groupValid_of_bool h9  (m % 16) hmod
    | 10 => exact groupValid_of_bool h10 (m % 16) hmod
    | 11 => exact groupValid_of_bool h11 (m % 16) hmod
    | 12 => exact groupValid_of_bool h12 (m % 16) hmod
    | 13 => exact groupValid_of_bool h13 (m % 16) hmod
    | 14 => exact groupValid_of_bool h14 (m % 16) hmod
    | 15 => exact groupValid_of_bool h15 (m % 16) hmod
    | _ + 16 => omega
  have ⟨hb, ha⟩ := step (m / 16) rfl hdiv
  rw [hrecon] at ha
  exact ⟨hb, ha⟩

end Bucket256

/-! ### Cross-Reference Classification (`R0`, `R1`, `R1_typography`, `R2`, `R3`) -/

/-- Reference origin: prose only, DILA LEGI LIENS only, or confirmed in both. -/
inductive RefSource where
  | text
  | liens
  | both
  deriving Repr, DecidableEq, BEq

/-- Complete Round 2 kernel classification of a cross-reference. -/
inductive RefStatus where
  | resolved
  | r0NotYetInForce
  | r1Missing
  | r1Typography
  | r2Repealed
  | r3WrongLevel
  | r3WrongCode
  | r3AmbiguousCode
  deriving Repr, DecidableEq, BEq

/-- A cross-reference extracted from a live Code du travail article. -/
structure Ref where
  sourceNum        : String
  sourceId         : String
  targetCodeIdx    : Nat
  targetPrefix     : Nat
  targetStemKey    : Nat
  targetCompactKey : Nat
  targetNum        : String
  refSource        : RefSource
  codeExplicit     : Bool
  isRangeEnd       : Bool
  isAncienneSrc    : Bool
  deriving Repr, DecidableEq, BEq

/-- Check inside Lean that `targetPrefix`, `targetStemKey`, and `targetCompactKey`
    match the human-readable `targetNum` string (closing the key-vs-label gap). -/
def refKeysConsistent (r : Ref) : Bool :=
  let (pfx, stem) := splitNum r.targetNum
  Nat.blt r.targetCodeIdx 256 &&
  Nat.beq r.targetPrefix pfx &&
  Nat.beq r.targetStemKey (encStr stem) &&
  Nat.beq r.targetCompactKey (encStr (compactStr r.targetNum))

/-- Check whether a reference resolves to a live article in its target code. -/
def resolves (liveIdx : Bucket256) (r : Ref) : Bool :=
  liveIdx.contains (makeCodeKey r.targetCodeIdx r.targetPrefix r.targetStemKey)

/-- Check whether an R↔D level twin exists live in the target code (tested BEFORE R2). -/
def hasLiveRDTwin (liveIdx : Bucket256) (codeIdx pfx stemKey : Nat) : Bool :=
  (Nat.beq pfx pfxR && liveIdx.contains (makeCodeKey codeIdx pfxD stemKey)) ||
  (Nat.beq pfx pfxD && liveIdx.contains (makeCodeKey codeIdx pfxR stemKey))

/-- Check whether any alternative prefix (L / R / D / A / bare) exists live in the target code. -/
def hasLiveAltLevel (liveIdx : Bucket256) (codeIdx pfx stemKey : Nat) : Bool :=
  (pfx != pfxL    && liveIdx.contains (makeCodeKey codeIdx pfxL    stemKey)) ||
  (pfx != pfxR    && liveIdx.contains (makeCodeKey codeIdx pfxR    stemKey)) ||
  (pfx != pfxD    && liveIdx.contains (makeCodeKey codeIdx pfxD    stemKey)) ||
  (pfx != pfxA    && liveIdx.contains (makeCodeKey codeIdx pfxA    stemKey)) ||
  (pfx != pfxBare && liveIdx.contains (makeCodeKey codeIdx pfxBare stemKey))

/-- Check inside Lean whether an unqualified missing CDT target is a 1-digit chapter typo
    for a live article in the source article's chapter (tested before `R3_wrong_code`). -/
def isOneDigitSourceChapterTypo (liveIdx : Bucket256) (r : Ref) : Bool :=
  match splitFourDigitChapter r.sourceNum, splitFourDigitChapter r.targetNum with
  | some (_, srcCh, _), some (_, tgtCh, tgtRest) =>
    if Nat.beq (charDiffCount srcCh tgtCh) 1 then
      let candStem := String.ofList (srcCh ++ ('-' :: tgtRest))
      liveIdx.contains (makeCodeKey 0 r.targetPrefix (encStr candStem))
    else
      false
  | _, _ => false

/-- Complete, deterministic Round 2 kernel classifier for all reference statuses. -/
def classifyRef
    (liveIdx : Bucket256)
    (futureIdx : Bucket256)
    (inactiveIdx : Bucket256)
    (otherCodesLiveIdx : Bucket256)
    (compactLiveIdx : Bucket256)
    (r : Ref) : RefStatus :=
  let k := makeCodeKey r.targetCodeIdx r.targetPrefix r.targetStemKey
  if liveIdx.contains k then
    .resolved
  else if futureIdx.contains k then
    .r0NotYetInForce
  else if inactiveIdx.contains k then
    if hasLiveRDTwin liveIdx r.targetCodeIdx r.targetPrefix r.targetStemKey then
      .r3WrongLevel
    else if Nat.beq r.targetCodeIdx 0 && !r.codeExplicit && !r.isAncienneSrc &&
            isThreeDigitPrefixed r.targetNum &&
            otherCodesLiveIdx.contains (makeStemKey r.targetPrefix r.targetStemKey) then
      .r3AmbiguousCode
    else
      .r2Repealed
  else if hasLiveAltLevel liveIdx r.targetCodeIdx r.targetPrefix r.targetStemKey then
    .r3WrongLevel
  else if compactLiveIdx.contains (makeCompactKey r.targetCodeIdx r.targetCompactKey) then
    .r1Typography
  else if Nat.beq r.targetCodeIdx 0 && !r.codeExplicit &&
          !isOneDigitSourceChapterTypo liveIdx r &&
          otherCodesLiveIdx.contains (makeStemKey r.targetPrefix r.targetStemKey) then
    .r3WrongCode
  else
    .r1Missing

/-- Equivalence: `classifyRef` returns `.resolved` iff `resolves` returns `true`. -/
theorem classifyRef_resolved_iff
    (liveIdx futureIdx inactiveIdx otherIdx compactIdx : Bucket256) (r : Ref) :
    (classifyRef liveIdx futureIdx inactiveIdx otherIdx compactIdx r == .resolved) = resolves liveIdx r := by
  unfold classifyRef resolves
  dsimp only
  cases h1 : liveIdx.contains (makeCodeKey r.targetCodeIdx r.targetPrefix r.targetStemKey)
  · simp only [Bool.false_eq_true, ↓reduceIte]
    cases futureIdx.contains (makeCodeKey r.targetCodeIdx r.targetPrefix r.targetStemKey)
    · simp only [Bool.false_eq_true, ↓reduceIte]
      cases inactiveIdx.contains (makeCodeKey r.targetCodeIdx r.targetPrefix r.targetStemKey)
      · simp only [Bool.false_eq_true, ↓reduceIte]
        cases hasLiveAltLevel liveIdx r.targetCodeIdx r.targetPrefix r.targetStemKey
        · simp only [Bool.false_eq_true, ↓reduceIte]
          cases compactIdx.contains (makeCompactKey r.targetCodeIdx r.targetCompactKey)
          · simp only [Bool.false_eq_true, ↓reduceIte]
            split <;> rfl
          · rfl
        · rfl
      · simp only [↓reduceIte]
        cases hasLiveRDTwin liveIdx r.targetCodeIdx r.targetPrefix r.targetStemKey
        · simp only [Bool.false_eq_true, ↓reduceIte]
          split <;> rfl
        · rfl
    · rfl
  · simp only [↓reduceIte]
    rfl

/-- Exact equivalence allowing any non-`.resolved` status filter over `allRefs` to be proved
    by filtering only `expectedUnresolved` (same theorem statement, 50x faster kernel reduction). -/
theorem filter_classify_eq_of_unresolved
    (liveIdx futureIdx inactiveIdx otherIdx compactIdx : Bucket256)
    {allRefs expectedUnres expected : List Ref}
    {st : RefStatus} (hne : st ≠ .resolved)
    (hunres : allRefs.filter (fun r => !resolves liveIdx r) = expectedUnres)
    (hsub : expectedUnres.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherIdx compactIdx r == st) = expected) :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherIdx compactIdx r == st) = expected := by
  rw [← hsub, ← hunres, List.filter_filter]
  congr 1
  funext r
  have hiff := classifyRef_resolved_iff liveIdx futureIdx inactiveIdx otherIdx compactIdx r
  cases hres : resolves liveIdx r
  · simp
  · rw [hres] at hiff
    have hcl : classifyRef liveIdx futureIdx inactiveIdx otherIdx compactIdx r = .resolved := by
      cases hc : classifyRef liveIdx futureIdx inactiveIdx otherIdx compactIdx r <;>
        rw [hc] at hiff <;> first | rfl | cases hiff
    have hneq : (classifyRef liveIdx futureIdx inactiveIdx otherIdx compactIdx r == st) = false := by
      rw [hcl]
      cases st <;> first | exact absurd rfl hne | rfl
    simp [hneq]

/-- Propositional soundness wiring `Bucket256.Valid` into every shard's exact-filter theorem:
    every reference in `expected` is genuinely absent from ALL 256 buckets of `liveIdx`. -/
theorem not_mem_liveIdx_of_unresolved
    {liveIdx : Bucket256} (hval : liveIdx.Valid)
    {allRefs expected : List Ref}
    (hfilt : allRefs.filter (fun r => !resolves liveIdx r) = expected) :
    ∀ r ∈ expected, ¬ liveIdx.Mem (makeCodeKey r.targetCodeIdx r.targetPrefix r.targetStemKey) := by
  intro r hr
  rw [← hfilt] at hr
  have hmem := List.mem_filter.mp hr
  have hfalse : resolves liveIdx r = false := by
    cases h : resolves liveIdx r
    · rfl
    · simp [h] at hmem
  exact Bucket256.not_mem_of_contains_false hval hfalse

/-! ### CDT Live Article Records, Date-Based `inForceAt`, and N1 Duplicate Numbering -/

structure LiveArticle where
  numKey     : Nat
  num        : String
  legiarti   : String
  etat       : String
  dateDebut  : String
  dateFin    : String
  sectionStr : String
  deriving Repr, DecidableEq, BEq

/-- Date-based "in force at day T" predicate defined directly in Lean (ISO `YYYY-MM-DD`):
    `dateDebut <= day < dateFin` and `etat` not in `{ANNULE, MODIFIE_MORT_NE}`. -/
def inForceAt (day : String) (a : LiveArticle) : Bool :=
  a.etat != "ANNULE" &&
  a.etat != "MODIFIE_MORT_NE" &&
  a.dateDebut != "" &&
  decide (a.dateDebut ≤ day) &&
  (a.dateFin == "" || decide (day < a.dateFin))

/-- Compute the `liveIdx` key (codeIdx = 0) of a CDT article directly from its `num` string. -/
def cdtLiveKey (num : String) : Nat :=
  let (pfx, stem) := splitNum num
  makeCodeKey 0 pfx (encStr stem)

/-- Check that a CDT live record is in force at `day`, has consistent `numKey`, and exists in `liveIdx`. -/
def liveArticleConsistent (day : String) (liveIdx : Bucket256) (a : LiveArticle) : Bool :=
  inForceAt day a &&
  Nat.beq a.numKey (encStr a.num) &&
  liveIdx.contains (cdtLiveKey a.num)

def isSortedByKey : List LiveArticle → Bool
  | [] => true
  | [_] => true
  | a :: b :: rest => Nat.ble a.numKey b.numKey && isSortedByKey (b :: rest)

def findAdjacentDuplicates : List LiveArticle → List (LiveArticle × LiveArticle)
  | [] => []
  | [_] => []
  | a :: b :: rest =>
    if Nat.beq a.numKey b.numKey then
      (a, b) :: findAdjacentDuplicates (b :: rest)
    else
      findAdjacentDuplicates (b :: rest)

private theorem head_le_of_sorted {a : LiveArticle} {xs : List LiveArticle}
    (hsort : isSortedByKey (a :: xs) = true) :
    ∀ x, x ∈ xs → a.numKey ≤ x.numKey := by
  induction xs generalizing a with
  | nil => intro _ hx; cases hx
  | cons b rest ih =>
    simp only [isSortedByKey, Bool.and_eq_true, Nat.ble_eq] at hsort
    intro x hx
    cases hx with
    | head => exact hsort.1
    | tail _ hmem => exact Nat.le_trans hsort.1 (ih hsort.2 x hmem)

/-- Completeness of `findAdjacentDuplicates` on any sorted list:
    if any element in `xs` has the same `numKey` as an earlier element `a`,
    then `findAdjacentDuplicates` is guaranteed to report an adjacent duplicate pair with that `numKey`. -/
theorem adj_dup_complete :
    ∀ (xs : List LiveArticle), isSortedByKey xs = true →
      ∀ (a b : LiveArticle), (∃ p q r, xs = p ++ a :: q ++ b :: r) →
        a.numKey = b.numKey →
        ∃ x y, (x, y) ∈ findAdjacentDuplicates xs ∧ x.numKey = a.numKey := by
  intro xs hsort a b ⟨p, q, r, hxs⟩ heq
  subst hxs
  induction p with
  | nil =>
    cases q with
    | nil =>
      refine ⟨a, b, ?_, rfl⟩
      simp [findAdjacentDuplicates, heq]
    | cons c q' =>
      simp only [List.nil_append, List.cons_append] at hsort ⊢
      have hle_ac : a.numKey ≤ c.numKey := by
        simp only [isSortedByKey, Bool.and_eq_true, Nat.ble_eq] at hsort
        exact hsort.1
      have hle_cb : c.numKey ≤ b.numKey := by
        simp only [isSortedByKey, Bool.and_eq_true] at hsort
        exact head_le_of_sorted hsort.2 b (by simp)
      have hac : a.numKey = c.numKey := Nat.le_antisymm hle_ac (heq ▸ hle_cb)
      refine ⟨a, c, ?_, rfl⟩
      simp [findAdjacentDuplicates, hac]
  | cons d p' ih =>
    simp only [List.cons_append] at hsort ⊢
    cases htail : p' ++ a :: q ++ b :: r with
    | nil =>
      have : a ∈ ([] : List LiveArticle) := by rw [← htail]; simp
      cases this
    | cons e rest =>
      have hsort_tail : isSortedByKey (e :: rest) = true := by
        rw [htail] at hsort
        simp only [isSortedByKey, Bool.and_eq_true] at hsort
        exact hsort.2
      rw [← htail] at hsort_tail
      have ⟨x, y, hmem, hkey⟩ := ih hsort_tail
      rw [htail] at hmem
      simp only [findAdjacentDuplicates]
      split
      · exact ⟨x, y, List.Mem.tail _ hmem, hkey⟩
      · exact ⟨x, y, hmem, hkey⟩

/-- Corollary: when a sorted list has `findAdjacentDuplicates xs = []`, no two distinct
    positions in `xs` can share the same `numKey` (proves `N1 = 0`). -/
theorem no_dups_of_adj_empty {xs : List LiveArticle}
    (hsort : isSortedByKey xs = true)
    (hempty : findAdjacentDuplicates xs = []) :
    ∀ a b, (∃ p q r, xs = p ++ a :: q ++ b :: r) → a.numKey ≠ b.numKey := by
  intro a b hsplit heq
  have ⟨x, y, hmem, _⟩ := adj_dup_complete xs hsort a b hsplit heq
  rw [hempty] at hmem
  cases hmem

/-- Check pairwise distinctness of `(sectionStr, num)` on a small list (e.g. live annexes). -/
def allPairwiseDistinctSecNum : List LiveArticle → Bool
  | [] => true
  | a :: rest =>
    rest.all (fun b => a.sectionStr != b.sectionStr || a.num != b.num) &&
    allPairwiseDistinctSecNum rest

/-! ### D1: Decree Coherence (Chapter Prefix Lookup) -/

structure DecreeCall where
  sourceNum  : String
  sourceId   : String
  chapterKey : Nat
  chapterStr : String
  deriving Repr, DecidableEq, BEq

def decreeKeyConsistent (d : DecreeCall) : Bool :=
  Nat.beq d.chapterKey (encStr d.chapterStr)

/-! ### Data Provenance Record -/

structure SourceFile where
  name      : String
  sizeBytes : Nat
  sha256    : String
  deriving Repr, DecidableEq, BEq

end CodeDuTravail
