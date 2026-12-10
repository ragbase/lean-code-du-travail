import CodeDuTravail.Kernel
import CodeDuTravail.Index.All

set_option maxRecDepth 8192
namespace CodeDuTravail.Shards.RegPart4_L5_B
open CodeDuTravail.Index

def allRefs : List Ref := [
  { sourceNum := "R4544-6", sourceId := "LEGIARTI000022849116", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338865172131129, targetCompactKey := 371859110639161, targetNum := "R4226-9", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
]

def expectedUnresolved : List Ref := []

def expectedR0 : List Ref := []

def expectedR1 : List Ref := []

def expectedR1Typo : List Ref := []

def expectedR2 : List Ref := []

def expectedR3Level : List Ref := []

def expectedR3Code : List Ref := []

def expectedR3Ambig : List Ref := []

theorem keys_match_text :
    allRefs.all refKeysConsistent = true := by decide

theorem unresolved_exact :
    allRefs.filter (fun r => !resolves liveIdx r) = expectedUnresolved := by decide

theorem unresolved_not_mem_liveIdx :
    ∀ r ∈ expectedUnresolved, ¬ liveIdx.Mem (makeCodeKey r.targetCodeIdx r.targetPrefix r.targetStemKey) :=
  not_mem_liveIdx_of_unresolved liveIdx_valid unresolved_exact

theorem r0_not_yet_in_force_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r0NotYetInForce) = expectedR0 :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r1_missing_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r1Missing) = expectedR1 :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r1_typography_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r1Typography) = expectedR1Typo :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r2_repealed_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r2Repealed) = expectedR2 :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r3_wrong_level_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r3WrongLevel) = expectedR3Level :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r3_wrong_code_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r3WrongCode) = expectedR3Code :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r3_ambiguous_code_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r3AmbiguousCode) = expectedR3Ambig :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem counts_ok : allRefs.length = 1 ∧ expectedUnresolved.length = 0 ∧ expectedR0.length = 0 ∧ expectedR1.length = 0 ∧ expectedR1Typo.length = 0 ∧ expectedR2.length = 0 ∧ expectedR3Level.length = 0 ∧ expectedR3Code.length = 0 ∧ expectedR3Ambig.length = 0 := by decide

end CodeDuTravail.Shards.RegPart4_L5_B
