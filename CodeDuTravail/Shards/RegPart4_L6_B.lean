import CodeDuTravail.Kernel
import CodeDuTravail.Index.All

set_option maxRecDepth 8192
namespace CodeDuTravail.Shards.RegPart4_L6_B
open CodeDuTravail.Index

def allRefs : List Ref := [
  { sourceNum := "R4642-4", sourceId := "LEGIARTI000045651877", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338882385292594, targetCompactKey := 371859177878066, targetNum := "R4642-2", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4642-5", sourceId := "LEGIARTI000030975584", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338882385292595, targetCompactKey := 371859177878067, targetNum := "R4642-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4642-5", sourceId := "LEGIARTI000030975584", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338882385292596, targetCompactKey := 371859177878068, targetNum := "R4642-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4642-6", sourceId := "LEGIARTI000045651872", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338882385292594, targetCompactKey := 371859177878066, targetNum := "R4642-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4642-6", sourceId := "LEGIARTI000045651872", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338882385292596, targetCompactKey := 371859177878068, targetNum := "R4642-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4642-8", sourceId := "LEGIARTI000030975566", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338882385292596, targetCompactKey := 371859177878068, targetNum := "R4642-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4642-8", sourceId := "LEGIARTI000030975566", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338882385292597, targetCompactKey := 371859177878069, targetNum := "R4642-5", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-1", sourceId := "LEGIARTI000018527744", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338882385358129, targetCompactKey := 365262108111665, targetNum := "L4643-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-12", sourceId := "LEGIARTI000018527711", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338882385358133, targetCompactKey := 371859177878325, targetNum := "R4643-5", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-30", sourceId := "LEGIARTI000043128519", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338886629862705, targetCompactKey := 365262124691761, targetNum := "L4711-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-31", sourceId := "LEGIARTI000036483428", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 86753890651681584, targetCompactKey := 95195949536850736, targetNum := "R4643-30", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-32", sourceId := "LEGIARTI000036484019", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 86187629312029239, targetCompactKey := 93504887718228535, targetNum := "L2315-27", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-32", sourceId := "LEGIARTI000036484019", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 86187629312029488, targetCompactKey := 93504887718228784, targetNum := "L2315-30", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-34", sourceId := "LEGIARTI000018527662", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 86753890651681585, targetCompactKey := 95195949536850737, targetNum := "R4643-31", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-34", sourceId := "LEGIARTI000018527662", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 343258906701105, targetCompactKey := 371876273664817, targetNum := "R8113-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-36", sourceId := "LEGIARTI000018527656", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 86753890651681592, targetCompactKey := 95195949536850744, targetNum := "R4643-38", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-37", sourceId := "LEGIARTI000036483888", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 86753877750001974, targetCompactKey := 93507099626189110, targetNum := "L4612-16", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4643-5", sourceId := "LEGIARTI000018527726", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 86753890651681081, targetCompactKey := 95195949536850233, targetNum := "R4643-19", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4644-1", sourceId := "LEGIARTI000036483822", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338882385423665, targetCompactKey := 365262108111921, targetNum := "L4644-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4644-3", sourceId := "LEGIARTI000025275517", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338882385423665, targetCompactKey := 365262108111921, targetNum := "L4644-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4644-4", sourceId := "LEGIARTI000025275519", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338882385423666, targetCompactKey := 371859177878578, targetNum := "R4644-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4644-5", sourceId := "LEGIARTI000025275521", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338882351869241, targetCompactKey := 371859177747513, targetNum := "R4624-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
]

def expectedUnresolved : List Ref := [
  { sourceNum := "R4643-37", sourceId := "LEGIARTI000036483888", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 86753877750001974, targetCompactKey := 93507099626189110, targetNum := "L4612-16", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
]

def expectedR0 : List Ref := []

def expectedR1 : List Ref := []

def expectedR1Typo : List Ref := []

def expectedR2 : List Ref := [
  { sourceNum := "R4643-37", sourceId := "LEGIARTI000036483888", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 86753877750001974, targetCompactKey := 93507099626189110, targetNum := "L4612-16", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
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

theorem counts_ok : allRefs.length = 22 ∧ expectedUnresolved.length = 1 ∧ expectedR0.length = 0 ∧ expectedR1.length = 0 ∧ expectedR1Typo.length = 0 ∧ expectedR2.length = 1 ∧ expectedR3Level.length = 0 ∧ expectedR3Code.length = 0 ∧ expectedR3Ambig.length = 0 := by decide

end CodeDuTravail.Shards.RegPart4_L6_B
