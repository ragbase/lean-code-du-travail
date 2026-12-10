import CodeDuTravail.Kernel
import CodeDuTravail.Index.All

set_option maxRecDepth 8192
namespace CodeDuTravail.Shards.RegPart4_L8
open CodeDuTravail.Index

def allRefs : List Ref := [
  { sourceNum := "R4822-1", sourceId := "LEGIARTI000041541608", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338890941672753, targetCompactKey := 365262141534769, targetNum := "L4822-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4823-1", sourceId := "LEGIARTI000047522212", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338882385423665, targetCompactKey := 365262108111921, targetNum := "L4644-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4823-1", sourceId := "LEGIARTI000047522212", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338890941738289, targetCompactKey := 365262141535025, targetNum := "L4823-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4823-2", sourceId := "LEGIARTI000047522218", targetCodeIdx := 37, targetPrefix := 1, targetStemKey := 1328054152497, targetCompactKey := 1426821886513, targetNum := "L562-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4823-2", sourceId := "LEGIARTI000047522218", targetCodeIdx := 37, targetPrefix := 2, targetStemKey := 335566686990641, targetCompactKey := 371846225932593, targetNum := "R125-11", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4823-4", sourceId := "LEGIARTI000047522229", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338882385423665, targetCompactKey := 365262108111921, targetNum := "L4644-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4823-4", sourceId := "LEGIARTI000047522229", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338890941738290, targetCompactKey := 365262141535026, targetNum := "L4823-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4823-5", sourceId := "LEGIARTI000047522233", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338890941738290, targetCompactKey := 371859211301682, targetNum := "R4823-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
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

theorem counts_ok : allRefs.length = 8 ∧ expectedUnresolved.length = 0 ∧ expectedR0.length = 0 ∧ expectedR1.length = 0 ∧ expectedR1Typo.length = 0 ∧ expectedR2.length = 0 ∧ expectedR3Level.length = 0 ∧ expectedR3Code.length = 0 ∧ expectedR3Ambig.length = 0 := by decide

end CodeDuTravail.Shards.RegPart4_L8
