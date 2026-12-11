import Lean
import CodeDuTravail
open Lean Elab Command

def auditAx : CommandElabM Unit := do
  let env ← getEnv
  let mut nThm : Nat := 0
  let mut nClean : Nat := 0
  let mut nStd : Nat := 0
  let mut bad : Array String := #[]
  let stdAx : List Name := [``propext, ``Classical.choice, ``Quot.sound]
  for (name, ci) in env.constants.toList do
    if (`CodeDuTravail).isPrefixOf name then
      if let .thmInfo _ := ci then
        nThm := nThm + 1
        let axs ← liftCoreM <| Lean.collectAxioms name
        let nonStd := axs.filter (fun a => !stdAx.contains a)
        if axs.isEmpty then
          nClean := nClean + 1
        else if nonStd.isEmpty then
          nStd := nStd + 1
        else
          for a in nonStd do
            bad := bad.push s!"{name}:{a}"
  logInfo m!"Named theorems (private ones not included): {nThm}; zero-axiom: {nClean}; std-only: {nStd}; BAD: {bad.size} {bad.toList.take 20}"

#eval auditAx
