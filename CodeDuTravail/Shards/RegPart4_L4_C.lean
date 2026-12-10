import CodeDuTravail.Kernel
import CodeDuTravail.Index.All

set_option maxRecDepth 8192
namespace CodeDuTravail.Shards.RegPart4_L4_C
open CodeDuTravail.Index

def allRefs : List Ref := [
  { sourceNum := "R4462-36", sourceId := "LEGIARTI000036483508", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 86751700201583410, targetCompactKey := 95195940980405042, targetNum := "R4462-32", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-36", sourceId := "LEGIARTI000036483508", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 343258906570040, targetCompactKey := 371876273664312, targetNum := "R8111-8", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-4", sourceId := "LEGIARTI000036483693", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 86751700201583408, targetCompactKey := 95195940980405040, targetNum := "R4462-30", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-4", sourceId := "LEGIARTI000036483693", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 86751700201583412, targetCompactKey := 95195940980405044, targetNum := "R4462-34", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-5", sourceId := "LEGIARTI000036483788", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338878073548082, targetCompactKey := 365262091268658, targetNum := "L4532-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-5", sourceId := "LEGIARTI000036483788", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338878073548089, targetCompactKey := 365262091268665, targetNum := "L4532-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-5", sourceId := "LEGIARTI000036483788", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338873828912433, targetCompactKey := 371859144454705, targetNum := "R4462-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-5", sourceId := "LEGIARTI000036483788", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 86751700201582900, targetCompactKey := 95195940980404532, targetNum := "R4462-14", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-5", sourceId := "LEGIARTI000036483788", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338873828912435, targetCompactKey := 371859144454707, targetNum := "R4462-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-5", sourceId := "LEGIARTI000036483788", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338878039928113, targetCompactKey := 371859160903985, targetNum := "R4511-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-5", sourceId := "LEGIARTI000036483788", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338878039993654, targetCompactKey := 371859160904246, targetNum := "R4512-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-5", sourceId := "LEGIARTI000036483788", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338878040190260, targetCompactKey := 371859160905012, targetNum := "R4515-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-9", sourceId := "LEGIARTI000028140403", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 86749484082344504, targetCompactKey := 95195932323689016, targetNum := "R4227-28", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4462-9", sourceId := "LEGIARTI000028140403", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 86749484082344755, targetCompactKey := 95195932323689267, targetNum := "R4227-33", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R4463-2", sourceId := "LEGIARTI000051676927", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 22207586424333741361, targetCompactKey := 93507078168064817, targetNum := "L4121-3-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4463-3", sourceId := "LEGIARTI000051676931", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338873828977970, targetCompactKey := 371859144454962, targetNum := "R4463-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4463-7", sourceId := "LEGIARTI000051676939", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338873828977971, targetCompactKey := 371859144454963, targetNum := "R4463-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4463-8", sourceId := "LEGIARTI000051676941", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338878073548088, targetCompactKey := 365262091268664, targetNum := "L4532-8", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4463-8", sourceId := "LEGIARTI000051676941", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 338878073548089, targetCompactKey := 365262091268665, targetNum := "L4532-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R4463-8", sourceId := "LEGIARTI000051676941", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 338878039993654, targetCompactKey := 371859160904246, targetNum := "R4512-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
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

end CodeDuTravail.Shards.RegPart4_L4_C
