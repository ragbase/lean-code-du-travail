import CodeDuTravail.Kernel
import CodeDuTravail.Index.All

set_option maxRecDepth 8192
namespace CodeDuTravail.Shards.RegPart5_L2_B
open CodeDuTravail.Index

def allRefs : List Ref := [
  { sourceNum := "R5221-46", sourceId := "LEGIARTI000018525686", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 87875405363360055, targetCompactKey := 93511480593428791, targetNum := "L8271-17", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-47", sourceId := "LEGIARTI000031310726", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 339973256588594, targetCompactKey := 371863439094066, targetNum := "R5411-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-47", sourceId := "LEGIARTI000031310726", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 339973256588595, targetCompactKey := 371863439094067, targetNum := "R5411-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-47", sourceId := "LEGIARTI000031310726", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 339973256588598, targetCompactKey := 371863439094070, targetNum := "R5411-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-48", sourceId := "LEGIARTI000053963937", targetCodeIdx := 7, targetPrefix := 1, targetStemKey := 1323675233585, targetCompactKey := 1426804781361, targetNum := "L411-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-6", sourceId := "LEGIARTI000043325644", targetCodeIdx := 7, targetPrefix := 1, targetStemKey := 338865221873968, targetCompactKey := 365262041067824, targetNum := "L425-10", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-6", sourceId := "LEGIARTI000043325644", targetCodeIdx := 7, targetPrefix := 2, targetStemKey := 338869449732406, targetCompactKey := 371859127349558, targetNum := "R431-16", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-6", sourceId := "LEGIARTI000043325644", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 339964683431218, targetCompactKey := 371863405605170, targetNum := "R5221-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-6", sourceId := "LEGIARTI000043325644", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87030958958391858, targetCompactKey := 95197031834923570, targetNum := "R5221-22", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-6", sourceId := "LEGIARTI000043325644", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 339964683431219, targetCompactKey := 371863405605171, targetNum := "R5221-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-7", sourceId := "LEGIARTI000043325673", targetCodeIdx := 7, targetPrefix := 3, targetStemKey := 1323692010806, targetCompactKey := 1392445108534, targetNum := "D421-6", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-7", sourceId := "LEGIARTI000043325673", targetCodeIdx := 7, targetPrefix := 3, targetStemKey := 338865171542323, targetCompactKey := 356465947849011, targetNum := "D422-13", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-7", sourceId := "LEGIARTI000043325673", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 341064195058993, targetCompactKey := 365270630805809, targetNum := "L6221-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-7", sourceId := "LEGIARTI000043325673", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 341068490288433, targetCompactKey := 365270647584049, targetNum := "L6325-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-7", sourceId := "LEGIARTI000043325673", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 339964683431218, targetCompactKey := 371863405605170, targetNum := "R5221-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5221-7", sourceId := "LEGIARTI000043325673", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 339964683431222, targetCompactKey := 371863405605174, targetNum := "R5221-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5224-1", sourceId := "LEGIARTI000018525570", targetCodeIdx := 12, targetPrefix := 0, targetStemKey := 335570931626289, targetCompactKey := 1310823952689, targetNum := "132-11", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5224-1", sourceId := "LEGIARTI000018525570", targetCodeIdx := 12, targetPrefix := 0, targetStemKey := 335570931626293, targetCompactKey := 1310823952693, targetNum := "132-15", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5224-1", sourceId := "LEGIARTI000018525570", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339964683431224, targetCompactKey := 365266335838520, targetNum := "L5221-8", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R5224-1", sourceId := "LEGIARTI000018525570", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339964683431225, targetCompactKey := 365266335838521, targetNum := "L5221-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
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

theorem counts_ok : allRefs.length = 20 ∧ expectedUnresolved.length = 0 ∧ expectedR0.length = 0 ∧ expectedR1.length = 0 ∧ expectedR1Typo.length = 0 ∧ expectedR2.length = 0 ∧ expectedR3Level.length = 0 ∧ expectedR3Code.length = 0 ∧ expectedR3Ambig.length = 0 := by decide

end CodeDuTravail.Shards.RegPart5_L2_B
