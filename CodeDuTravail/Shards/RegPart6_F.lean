import CodeDuTravail.Kernel
import CodeDuTravail.Index.All

set_option maxRecDepth 8192
namespace CodeDuTravail.Shards.RegPart6_F
open CodeDuTravail.Index

def allRefs : List Ref := [
  { sourceNum := "R6523-23-1", sourceId := "LEGIARTI000050741564", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87029863758509108, targetCompactKey := 95197027556799540, targetNum := "R5132-44", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-23-1", sourceId := "LEGIARTI000050741564", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 5722035614975880147249, targetCompactKey := 24370720525239136561, targetNum := "R6123-3-11", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-23-1", sourceId := "LEGIARTI000050741564", targetCodeIdx := 33, targetPrefix := 1, targetStemKey := 1315169316145, targetCompactKey := 1426771555121, targetNum := "L263-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-24", sourceId := "LEGIARTI000046645520", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 341059900222771, targetCompactKey := 371867683795763, targetNum := "R6123-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-24", sourceId := "LEGIARTI000046645520", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 22351701620999531828, targetCompactKey := 95198127051715380, targetNum := "R6123-3-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-24", sourceId := "LEGIARTI000046645520", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87315732503540022, targetCompactKey := 95198144231584054, targetNum := "R6523-16", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-24", sourceId := "LEGIARTI000046645520", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87315732503540023, targetCompactKey := 95198144231584055, targetNum := "R6523-17", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-24", sourceId := "LEGIARTI000046645520", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87315732503540024, targetCompactKey := 95198144231584056, targetNum := "R6523-18", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-24", sourceId := "LEGIARTI000046645520", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87315732503540025, targetCompactKey := 95198144231584057, targetNum := "R6523-19", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-24", sourceId := "LEGIARTI000046645520", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87315732503540273, targetCompactKey := 95198144231584305, targetNum := "R6523-21", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-25", sourceId := "LEGIARTI000050746021", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 336666232499513, targetCompactKey := 371850521031225, targetNum := "R2272-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-25-1", sourceId := "LEGIARTI000050741566", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339960405241138, targetCompactKey := 365266319126834, targetNum := "L5131-2", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-25-1", sourceId := "LEGIARTI000050741566", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339960405306674, targetCompactKey := 365266319127090, targetNum := "L5132-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-25-1", sourceId := "LEGIARTI000050741566", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339968961621303, targetCompactKey := 365266352550199, targetNum := "L5311-7", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-25-1", sourceId := "LEGIARTI000050741566", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339973256588601, targetCompactKey := 365266369327417, targetNum := "L5411-9", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-25-1", sourceId := "LEGIARTI000050741566", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339977568464185, targetCompactKey := 365266386170681, targetNum := "L5523-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-25-1", sourceId := "LEGIARTI000050741566", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87029863758509108, targetCompactKey := 95197027556799540, targetNum := "R5132-44", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-25-1", sourceId := "LEGIARTI000050741566", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 5722035614975880147249, targetCompactKey := 24370720525239136561, targetNum := "R6123-3-11", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-25-1", sourceId := "LEGIARTI000050741566", targetCodeIdx := 33, targetPrefix := 1, targetStemKey := 1315169316145, targetCompactKey := 1426771555121, targetNum := "L263-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26", sourceId := "LEGIARTI000050746017", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87315732503540277, targetCompactKey := 95198144231584309, targetNum := "R6523-25", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-2", sourceId := "LEGIARTI000050746008", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87311334457028918, targetCompactKey := 95198127051714870, targetNum := "R6123-16", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-2", sourceId := "LEGIARTI000050746008", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 5722035614975880147248, targetCompactKey := 24370720525239136560, targetNum := "R6123-3-10", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-2", sourceId := "LEGIARTI000050746008", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 22351701620999531826, targetCompactKey := 95198127051715378, targetNum := "R6123-3-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-2", sourceId := "LEGIARTI000050746008", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 5722035614975880147504, targetCompactKey := 24370720525239136816, targetNum := "R6123-3-20", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R6523-26-2", sourceId := "LEGIARTI000050746008", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 22351701620999531827, targetCompactKey := 95198127051715379, targetNum := "R6123-3-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-2", sourceId := "LEGIARTI000050746008", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 22351701620999531833, targetCompactKey := 95198127051715385, targetNum := "R6123-3-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-3", sourceId := "LEGIARTI000037563099", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 341059900222771, targetCompactKey := 371867683795763, targetNum := "R6123-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-3", sourceId := "LEGIARTI000037563099", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 22351701620999531826, targetCompactKey := 95198127051715378, targetNum := "R6123-3-2", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R6523-26-4", sourceId := "LEGIARTI000041611671", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87311334457028913, targetCompactKey := 95198127051714865, targetNum := "R6123-11", refSource := RefSource.liens, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-4", sourceId := "LEGIARTI000041611671", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 341059900222771, targetCompactKey := 371867683795763, targetNum := "R6123-3", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-5", sourceId := "LEGIARTI000050746003", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 341059900222771, targetCompactKey := 365270614029107, targetNum := "L6123-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-5", sourceId := "LEGIARTI000050746003", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 336666232499513, targetCompactKey := 371850521031225, targetNum := "R2272-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-5", sourceId := "LEGIARTI000050746003", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87315732503540025, targetCompactKey := 95198144231584057, targetNum := "R6523-19", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-6", sourceId := "LEGIARTI000050745998", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 5722179730163939814709, targetCompactKey := 24370722724262327861, targetNum := "R6323-26-5", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-6", sourceId := "LEGIARTI000050745998", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87315732503540273, targetCompactKey := 95198144231584305, targetNum := "R6523-21", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-6", sourceId := "LEGIARTI000050745998", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 5722323845352015670581, targetCompactKey := 24370724923285583413, targetNum := "R6523-26-5", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-7", sourceId := "LEGIARTI000050741568", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339960405241138, targetCompactKey := 365266319126834, targetNum := "L5131-2", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-7", sourceId := "LEGIARTI000050741568", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339960405306674, targetCompactKey := 365266319127090, targetNum := "L5132-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-7", sourceId := "LEGIARTI000050741568", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339968961621303, targetCompactKey := 365266352550199, targetNum := "L5311-7", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-7", sourceId := "LEGIARTI000050741568", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339973256588601, targetCompactKey := 365266369327417, targetNum := "L5411-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-7", sourceId := "LEGIARTI000050741568", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339977568464184, targetCompactKey := 365266386170680, targetNum := "L5523-8", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-7", sourceId := "LEGIARTI000050741568", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87029863758509108, targetCompactKey := 95197027556799540, targetNum := "R5132-44", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-7", sourceId := "LEGIARTI000050741568", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 5722035614975880147249, targetCompactKey := 24370720525239136561, targetNum := "R6123-3-11", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-7", sourceId := "LEGIARTI000050741568", targetCodeIdx := 33, targetPrefix := 1, targetStemKey := 1315169316145, targetCompactKey := 1426771555121, targetNum := "L263-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-27", sourceId := "LEGIARTI000050924446", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 1332298789681, targetCompactKey := 371867717350193, targetNum := "R63231", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-27", sourceId := "LEGIARTI000050924446", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 85906162791558451, targetCompactKey := 365249172813107, targetNum := "L133-5-3", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-28", sourceId := "LEGIARTI000050924442", targetCodeIdx := 23, targetPrefix := 1, targetStemKey := 342163723202865, targetCompactKey := 365274925838641, targetNum := "L723-11", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-28", sourceId := "LEGIARTI000050924442", targetCodeIdx := 23, targetPrefix := 1, targetStemKey := 1336577043762, targetCompactKey := 1426855179058, targetNum := "L723-2", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-28", sourceId := "LEGIARTI000050924442", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87313533480285233, targetCompactKey := 95198135641650225, targetNum := "R6323-41", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-28", sourceId := "LEGIARTI000050924442", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1315085430065, targetCompactKey := 1426771227441, targetNum := "L213-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-28", sourceId := "LEGIARTI000050924442", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1315102338353, targetCompactKey := 1426771293489, targetNum := "L225-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-28", sourceId := "LEGIARTI000050924442", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1336627309876, targetCompactKey := 1426855375412, targetNum := "L752-4", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-29", sourceId := "LEGIARTI000051470304", targetCodeIdx := 23, targetPrefix := 1, targetStemKey := 342163723202865, targetCompactKey := 365274925838641, targetNum := "L723-11", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-29", sourceId := "LEGIARTI000051470304", targetCodeIdx := 23, targetPrefix := 1, targetStemKey := 1336577043762, targetCompactKey := 1426855179058, targetNum := "L723-2", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-29", sourceId := "LEGIARTI000051470304", targetCodeIdx := 23, targetPrefix := 1, targetStemKey := 342189459452980, targetCompactKey := 365275026371636, targetNum := "L781-44", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-29", sourceId := "LEGIARTI000051470304", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 87313533480285233, targetCompactKey := 95198135641650225, targetNum := "R6323-41", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-29", sourceId := "LEGIARTI000051470304", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1315085430065, targetCompactKey := 1426771227441, targetNum := "L213-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-29", sourceId := "LEGIARTI000051470304", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1315102338353, targetCompactKey := 1426771293489, targetNum := "L225-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-29", sourceId := "LEGIARTI000051470304", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1336627309876, targetCompactKey := 1426855375412, targetNum := "L752-4", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-3", sourceId := "LEGIARTI000018522082", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 341077080091955, targetCompactKey := 365270681137971, targetNum := "L6523-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
]

def expectedUnresolved : List Ref := [
  { sourceNum := "R6523-24", sourceId := "LEGIARTI000046645520", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 22351701620999531828, targetCompactKey := 95198127051715380, targetNum := "R6123-3-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-26-6", sourceId := "LEGIARTI000050745998", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 5722179730163939814709, targetCompactKey := 24370722724262327861, targetNum := "R6323-26-5", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R6523-27", sourceId := "LEGIARTI000050924446", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 1332298789681, targetCompactKey := 371867717350193, targetNum := "R63231", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
]

def expectedR0 : List Ref := []

def expectedR1 : List Ref := [
  { sourceNum := "R6523-26-6", sourceId := "LEGIARTI000050745998", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 5722179730163939814709, targetCompactKey := 24370722724262327861, targetNum := "R6323-26-5", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
]

def expectedR1Typo : List Ref := [
  { sourceNum := "R6523-27", sourceId := "LEGIARTI000050924446", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 1332298789681, targetCompactKey := 371867717350193, targetNum := "R63231", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
]

def expectedR2 : List Ref := [
  { sourceNum := "R6523-24", sourceId := "LEGIARTI000046645520", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 22351701620999531828, targetCompactKey := 95198127051715380, targetNum := "R6123-3-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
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

theorem counts_ok : allRefs.length = 60 ∧ expectedUnresolved.length = 3 ∧ expectedR0.length = 0 ∧ expectedR1.length = 1 ∧ expectedR1Typo.length = 1 ∧ expectedR2.length = 1 ∧ expectedR3Level.length = 0 ∧ expectedR3Code.length = 0 ∧ expectedR3Ambig.length = 0 := by decide

end CodeDuTravail.Shards.RegPart6_F
