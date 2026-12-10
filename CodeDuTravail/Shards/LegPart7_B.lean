import CodeDuTravail.Kernel
import CodeDuTravail.Index.All

set_option maxRecDepth 8192
namespace CodeDuTravail.Shards.LegPart7_B
open CodeDuTravail.Index

def allRefs : List Ref := [
  { sourceNum := "L7412-1", sourceId := "LEGIARTI000006904757", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343263218314550, targetCompactKey := 365279220740406, targetNum := "L8221-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7412-1", sourceId := "LEGIARTI000006904757", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1319380397363, targetCompactKey := 1426788004659, targetNum := "L313-3", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7412-3", sourceId := "LEGIARTI000006904759", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172279909681, targetCompactKey := 365274959262257, targetNum := "L7412-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7413-3", sourceId := "LEGIARTI000033025255", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343258906635569, targetCompactKey := 365279203897905, targetNum := "L8112-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7413-4", sourceId := "LEGIARTI000006904763", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343263235157297, targetCompactKey := 365279220806193, targetNum := "L8232-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7413-4", sourceId := "LEGIARTI000006904763", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343263235157299, targetCompactKey := 365279220806195, targetNum := "L8232-3", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "L7421-2", sourceId := "LEGIARTI000033025252", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343258906635569, targetCompactKey := 365279203897905, targetNum := "L8112-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7422-11", sourceId := "LEGIARTI000006904778", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172296686902, targetCompactKey := 365274959327798, targetNum := "L7422-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7422-4", sourceId := "LEGIARTI000006904771", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172296686901, targetCompactKey := 365274959327797, targetNum := "L7422-5", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7422-5", sourceId := "LEGIARTI000006904772", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172296686897, targetCompactKey := 365274959327793, targetNum := "L7422-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7422-5", sourceId := "LEGIARTI000006904772", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 87596107951845680, targetCompactKey := 93510389587915056, targetNum := "L7422-10", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7422-5", sourceId := "LEGIARTI000006904772", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 87596107951845681, targetCompactKey := 93510389587915057, targetNum := "L7422-11", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7422-5", sourceId := "LEGIARTI000006904772", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172296686899, targetCompactKey := 365274959327795, targetNum := "L7422-3", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "L7422-5", sourceId := "LEGIARTI000006904772", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172296686902, targetCompactKey := 365274959327798, targetNum := "L7422-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7422-5", sourceId := "LEGIARTI000006904772", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172296686903, targetCompactKey := 365274959327799, targetNum := "L7422-7", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7422-5", sourceId := "LEGIARTI000006904772", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172296686905, targetCompactKey := 365274959327801, targetNum := "L7422-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7422-9", sourceId := "LEGIARTI000006904776", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172279909681, targetCompactKey := 365274959262257, targetNum := "L7412-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7422-9", sourceId := "LEGIARTI000006904776", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172296686902, targetCompactKey := 365274959327798, targetNum := "L7422-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7424-2", sourceId := "LEGIARTI000006904783", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338860860058934, targetCompactKey := 365262024028470, targetNum := "L4111-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7424-2", sourceId := "LEGIARTI000006904783", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172296817969, targetCompactKey := 365274959328305, targetNum := "L7424-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7424-3", sourceId := "LEGIARTI000033025248", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 342172296817969, targetCompactKey := 365274959328305, targetNum := "L7424-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7424-3", sourceId := "LEGIARTI000033025248", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343258906635569, targetCompactKey := 365279203897905, targetNum := "L8112-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7511-1", sourceId := "LEGIARTI000006904786", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335579505044785, targetCompactKey := 365249206235441, targetNum := "L1511-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7521-1", sourceId := "LEGIARTI000018201590", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335579521822001, targetCompactKey := 365249206300977, targetNum := "L1521-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L7521-1", sourceId := "LEGIARTI000018201590", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335579521822004, targetCompactKey := 365249206300980, targetNum := "L1521-4", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false }
]

def expectedUnresolved : List Ref := [
  { sourceNum := "L7412-1", sourceId := "LEGIARTI000006904757", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1319380397363, targetCompactKey := 1426788004659, targetNum := "L313-3", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false }
]

def expectedR0 : List Ref := []

def expectedR1 : List Ref := []

def expectedR1Typo : List Ref := []

def expectedR2 : List Ref := [
  { sourceNum := "L7412-1", sourceId := "LEGIARTI000006904757", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1319380397363, targetCompactKey := 1426788004659, targetNum := "L313-3", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false }
]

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

theorem counts_ok : allRefs.length = 25 ∧ expectedUnresolved.length = 1 ∧ expectedR0.length = 0 ∧ expectedR1.length = 0 ∧ expectedR1Typo.length = 0 ∧ expectedR2.length = 1 ∧ expectedR3Level.length = 0 ∧ expectedR3Code.length = 0 ∧ expectedR3Ambig.length = 0 := by decide

end CodeDuTravail.Shards.LegPart7_B
