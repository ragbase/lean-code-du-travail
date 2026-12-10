import CodeDuTravail.Kernel
import CodeDuTravail.Index.All

set_option maxRecDepth 8192
namespace CodeDuTravail.Shards.LegPart8_B
open CodeDuTravail.Index

def allRefs : List Ref := [
  { sourceNum := "L8323-1-1", sourceId := "LEGIARTI000035885654", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343263218314547, targetCompactKey := 365279220740403, targetNum := "L8221-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L8323-1-2", sourceId := "LEGIARTI000035885668", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 22496103773020499252, targetCompactKey := 93511480593430068, targetNum := "L8271-6-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L8323-1-2", sourceId := "LEGIARTI000035885668", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1315085430065, targetCompactKey := 1426771227441, targetNum := "L213-1", refSource := RefSource.text, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L8323-1-2", sourceId := "LEGIARTI000035885668", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1336627309873, targetCompactKey := 1426855375409, targetNum := "L752-1", refSource := RefSource.text, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L8323-2-1", sourceId := "LEGIARTI000049048044", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343263268777265, targetCompactKey := 365279220937521, targetNum := "L8253-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L8323-3", sourceId := "LEGIARTI000049050064", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343263268973874, targetCompactKey := 365279220938290, targetNum := "L8256-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L8323-3", sourceId := "LEGIARTI000049050064", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343263268973878, targetCompactKey := 365279220938294, targetNum := "L8256-6", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "L8323-3", sourceId := "LEGIARTI000049050064", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343263268973880, targetCompactKey := 365279220938296, targetNum := "L8256-8", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L8323-3", sourceId := "LEGIARTI000049050064", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343267513412914, targetCompactKey := 365279237518130, targetNum := "L8323-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L8331-1", sourceId := "LEGIARTI000035902699", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335579505044785, targetCompactKey := 365249206235441, targetNum := "L1511-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "L8331-1", sourceId := "LEGIARTI000035902699", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 343263218380084, targetCompactKey := 365279220740660, targetNum := "L8222-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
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

theorem counts_ok : allRefs.length = 11 ∧ expectedUnresolved.length = 0 ∧ expectedR0.length = 0 ∧ expectedR1.length = 0 ∧ expectedR1Typo.length = 0 ∧ expectedR2.length = 0 ∧ expectedR3Level.length = 0 ∧ expectedR3Code.length = 0 ∧ expectedR3Ambig.length = 0 := by decide

end CodeDuTravail.Shards.LegPart8_B
