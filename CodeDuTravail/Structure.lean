import CodeDuTravail.Kernel
import CodeDuTravail.Provenance
import CodeDuTravail.Index.All
import CodeDuTravail.Structure.Chunk00
import CodeDuTravail.Structure.Chunk01
import CodeDuTravail.Structure.Chunk02
import CodeDuTravail.Structure.Chunk03
import CodeDuTravail.Structure.Chunk04
import CodeDuTravail.Structure.Chunk05
import CodeDuTravail.Structure.Chunk06
import CodeDuTravail.Structure.Chunk07
import CodeDuTravail.Structure.Chunk08
import CodeDuTravail.Structure.Chunk09
import CodeDuTravail.Structure.Chunk10
import CodeDuTravail.Structure.Chunk11
import CodeDuTravail.Structure.Chunk12
import CodeDuTravail.Structure.Chunk13
import CodeDuTravail.Structure.Chunk14
import CodeDuTravail.Structure.Chunk15
import CodeDuTravail.Structure.Chunk16
import CodeDuTravail.Structure.Chunk17
import CodeDuTravail.Structure.Chunk18
import CodeDuTravail.Structure.Chunk19
import CodeDuTravail.Structure.Chunk20
import CodeDuTravail.Structure.Chunk21
import CodeDuTravail.Structure.Chunk22
import CodeDuTravail.Structure.Chunk23
import CodeDuTravail.Structure.Chunk24
import CodeDuTravail.Structure.Chunk25
import CodeDuTravail.Structure.Chunk26
import CodeDuTravail.Structure.Chunk27
import CodeDuTravail.Structure.Chunk28
import CodeDuTravail.Structure.Chunk29
import CodeDuTravail.Structure.Chunk30
import CodeDuTravail.Structure.Chunk31

set_option maxRecDepth 8192
namespace CodeDuTravail.Structure
open CodeDuTravail.Provenance CodeDuTravail.Index

/-! Live Code du travail articles at snapshotDate (date-based `inForceAt`),
    `liveIdx` coverage + exact CDT count match (`liveIdx.countCode0`), and `N1 = 0`. -/

def liveAnnexes : List LiveArticle := [
  { numKey := 353417531062373, num := "Annexe", legiarti := "LEGIARTI000054612711", etat := "VIGUEUR", dateDebut := "2026-11-01", dateFin := "2999-01-01", sectionStr := "Partie réglementaire > Sixième partie : La formation professionnelle tout au long de la vie > Livre III : La formation professionnelle continue > Titre Ier : Dispositions générales > Annexe" },
  { numKey := 353417531062373, num := "Annexe", legiarti := "LEGIARTI000036483371", etat := "VIGUEUR", dateDebut := "2018-01-01", dateFin := "2999-01-01", sectionStr := "Partie réglementaire > Sixième partie : La formation professionnelle tout au long de la vie > Livre Ier : Principes généraux et organisation institutionnelle de la formation professionnelle > Titre II : Rôle des régions, de l'Etat et des institutions de la formation professionnelle > Chapitre III : Coordination des politiques de l'emploi, de l'orientation et de la formation professionnelles > Section 2 : Comité régional de l'emploi, de la formation et de l'orientation professionnelles > Sous-section 3 : Organisation et fonctionnement" },
  { numKey := 23161571315703685193, num := "Annexe I", legiarti := "LEGIARTI000038137262", etat := "ABROGE_DIFF", dateDebut := "2019-01-01", dateFin := "2029-03-01", sectionStr := "Partie réglementaire > Première partie : Les relations individuelles de travail > Livre Ier : Dispositions préliminaires > Titre IV : Egalité professionnelle entre les femmes et les hommes > Chapitre II bis : Mesures visant à supprimer les écarts de rémunération entre les femmes et les hommes dans l'entreprise et à assurer une répartition équilibrée de chaque sexe parmi les cadres dirigeants et les membres des instances dirigeantes > Annexes" },
  { numKey := 23161571315703685193, num := "Annexe I", legiarti := "LEGIARTI000040477365", etat := "VIGUEUR", dateDebut := "2020-01-01", dateFin := "2999-01-01", sectionStr := "Partie réglementaire > Quatrième partie : Santé et sécurité au travail > Livre IV : Prévention de certains risques d'exposition > Titre V : Prévention des risques d'exposition aux rayonnements > Chapitre II : Prévention des risques d'exposition aux rayonnements optiques artificiels > Annexes" },
  { numKey := 5929362256820143409481, num := "Annexe II", legiarti := "LEGIARTI000038137266", etat := "ABROGE_DIFF", dateDebut := "2019-01-01", dateFin := "2029-03-01", sectionStr := "Partie réglementaire > Première partie : Les relations individuelles de travail > Livre Ier : Dispositions préliminaires > Titre IV : Egalité professionnelle entre les femmes et les hommes > Chapitre II bis : Mesures visant à supprimer les écarts de rémunération entre les femmes et les hommes dans l'entreprise et à assurer une répartition équilibrée de chaque sexe parmi les cadres dirigeants et les membres des instances dirigeantes > Annexes" },
  { numKey := 5929362256820143409481, num := "Annexe II", legiarti := "LEGIARTI000023018851", etat := "VIGUEUR", dateDebut := "2010-07-05", dateFin := "2999-01-01", sectionStr := "Partie réglementaire > Quatrième partie : Santé et sécurité au travail > Livre IV : Prévention de certains risques d'exposition > Titre V : Prévention des risques d'exposition aux rayonnements > Chapitre II : Prévention des risques d'exposition aux rayonnements optiques artificiels > Annexes" },
  { numKey := 1517916737745956712827209, num := "Annexe III", legiarti := "LEGIARTI000027298793", etat := "VIGUEUR", dateDebut := "2010-07-05", dateFin := "2999-01-01", sectionStr := "Partie réglementaire > Quatrième partie : Santé et sécurité au travail > Livre IV : Prévention de certains risques d'exposition > Titre V : Prévention des risques d'exposition aux rayonnements > Chapitre II : Prévention des risques d'exposition aux rayonnements optiques artificiels > Annexes" },
  { numKey := 516520300309103565831183003009500260478738477570865252898319668, num := "Annexe a l'article R1422-4", legiarti := "LEGIARTI000053720846", etat := "VIGUEUR", dateDebut := "2026-03-27", dateFin := "2999-01-01", sectionStr := "Partie réglementaire > Première partie : Les relations individuelles de travail > Livre IV : La résolution des litiges - Le conseil de prud'hommes > Annexe" },
  { numKey := 33850674401057411255236124074949069141363662389505078758293409770801, num := "Annexe I a l'article R4312-1", legiarti := "LEGIARTI000024777412", etat := "VIGUEUR", dateDebut := "2011-11-11", dateFin := "2999-01-01", sectionStr := "Partie réglementaire > Quatrième partie : Santé et sécurité au travail > Livre III : Equipements de travail et moyens de protection > Titre Ier : Conception et mise sur le marché des équipements de travail et des moyens de protection > Annexes" },
  { numKey := 8665772646670697281399999688868731643728150120591562913920633560771894, num := "Annexe II a l'article R4312-6", legiarti := "LEGIARTI000024777415", etat := "VIGUEUR", dateDebut := "2011-11-11", dateFin := "2999-01-01", sectionStr := "Partie réglementaire > Quatrième partie : Santé et sécurité au travail > Livre III : Equipements de travail et moyens de protection > Titre Ier : Conception et mise sur le marché des équipements de travail et des moyens de protection > Annexes" }
]

def uniqueAnnexNums : List String := [
  "Annexe",
  "Annexe I",
  "Annexe II",
  "Annexe III",
  "Annexe a l'article R1422-4",
  "Annexe I a l'article R4312-1",
  "Annexe II a l'article R4312-6"
]

theorem liveAnnexes_length : liveAnnexes.length = 10 := by decide
theorem liveAnnexes_consistent : liveAnnexes.all (liveArticleConsistent snapshotDate liveIdx) = true := by decide
theorem liveAnnexes_distinct_sec_num : allPairwiseDistinctSecNum liveAnnexes = true := by decide
theorem uniqueAnnexNums_length : uniqueAnnexNums.length = 7 := by decide
theorem uniqueAnnexNums_in_liveIdx : uniqueAnnexNums.all (fun s => liveIdx.contains (cdtLiveKey s)) = true := by decide
theorem uniqueAnnexNums_are_annexes : uniqueAnnexNums.all isAnnexNum = true := by decide

theorem boundary_0_1_strict : (liveChunk0.getLast (by decide)).numKey < (liveChunk1.head (by decide)).numKey := by decide
theorem boundary_1_2_strict : (liveChunk1.getLast (by decide)).numKey < (liveChunk2.head (by decide)).numKey := by decide
theorem boundary_2_3_strict : (liveChunk2.getLast (by decide)).numKey < (liveChunk3.head (by decide)).numKey := by decide
theorem boundary_3_4_strict : (liveChunk3.getLast (by decide)).numKey < (liveChunk4.head (by decide)).numKey := by decide
theorem boundary_4_5_strict : (liveChunk4.getLast (by decide)).numKey < (liveChunk5.head (by decide)).numKey := by decide
theorem boundary_5_6_strict : (liveChunk5.getLast (by decide)).numKey < (liveChunk6.head (by decide)).numKey := by decide
theorem boundary_6_7_strict : (liveChunk6.getLast (by decide)).numKey < (liveChunk7.head (by decide)).numKey := by decide
theorem boundary_7_8_strict : (liveChunk7.getLast (by decide)).numKey < (liveChunk8.head (by decide)).numKey := by decide
theorem boundary_8_9_strict : (liveChunk8.getLast (by decide)).numKey < (liveChunk9.head (by decide)).numKey := by decide
theorem boundary_9_10_strict : (liveChunk9.getLast (by decide)).numKey < (liveChunk10.head (by decide)).numKey := by decide
theorem boundary_10_11_strict : (liveChunk10.getLast (by decide)).numKey < (liveChunk11.head (by decide)).numKey := by decide
theorem boundary_11_12_strict : (liveChunk11.getLast (by decide)).numKey < (liveChunk12.head (by decide)).numKey := by decide
theorem boundary_12_13_strict : (liveChunk12.getLast (by decide)).numKey < (liveChunk13.head (by decide)).numKey := by decide
theorem boundary_13_14_strict : (liveChunk13.getLast (by decide)).numKey < (liveChunk14.head (by decide)).numKey := by decide
theorem boundary_14_15_strict : (liveChunk14.getLast (by decide)).numKey < (liveChunk15.head (by decide)).numKey := by decide
theorem boundary_15_16_strict : (liveChunk15.getLast (by decide)).numKey < (liveChunk16.head (by decide)).numKey := by decide
theorem boundary_16_17_strict : (liveChunk16.getLast (by decide)).numKey < (liveChunk17.head (by decide)).numKey := by decide
theorem boundary_17_18_strict : (liveChunk17.getLast (by decide)).numKey < (liveChunk18.head (by decide)).numKey := by decide
theorem boundary_18_19_strict : (liveChunk18.getLast (by decide)).numKey < (liveChunk19.head (by decide)).numKey := by decide
theorem boundary_19_20_strict : (liveChunk19.getLast (by decide)).numKey < (liveChunk20.head (by decide)).numKey := by decide
theorem boundary_20_21_strict : (liveChunk20.getLast (by decide)).numKey < (liveChunk21.head (by decide)).numKey := by decide
theorem boundary_21_22_strict : (liveChunk21.getLast (by decide)).numKey < (liveChunk22.head (by decide)).numKey := by decide
theorem boundary_22_23_strict : (liveChunk22.getLast (by decide)).numKey < (liveChunk23.head (by decide)).numKey := by decide
theorem boundary_23_24_strict : (liveChunk23.getLast (by decide)).numKey < (liveChunk24.head (by decide)).numKey := by decide
theorem boundary_24_25_strict : (liveChunk24.getLast (by decide)).numKey < (liveChunk25.head (by decide)).numKey := by decide
theorem boundary_25_26_strict : (liveChunk25.getLast (by decide)).numKey < (liveChunk26.head (by decide)).numKey := by decide
theorem boundary_26_27_strict : (liveChunk26.getLast (by decide)).numKey < (liveChunk27.head (by decide)).numKey := by decide
theorem boundary_27_28_strict : (liveChunk27.getLast (by decide)).numKey < (liveChunk28.head (by decide)).numKey := by decide
theorem boundary_28_29_strict : (liveChunk28.getLast (by decide)).numKey < (liveChunk29.head (by decide)).numKey := by decide
theorem boundary_29_30_strict : (liveChunk29.getLast (by decide)).numKey < (liveChunk30.head (by decide)).numKey := by decide
theorem boundary_30_31_strict : (liveChunk30.getLast (by decide)).numKey < (liveChunk31.head (by decide)).numKey := by decide

theorem total_live_numbered : liveChunk0.length + liveChunk1.length + liveChunk2.length + liveChunk3.length + liveChunk4.length + liveChunk5.length + liveChunk6.length + liveChunk7.length + liveChunk8.length + liveChunk9.length + liveChunk10.length + liveChunk11.length + liveChunk12.length + liveChunk13.length + liveChunk14.length + liveChunk15.length + liveChunk16.length + liveChunk17.length + liveChunk18.length + liveChunk19.length + liveChunk20.length + liveChunk21.length + liveChunk22.length + liveChunk23.length + liveChunk24.length + liveChunk25.length + liveChunk26.length + liveChunk27.length + liveChunk28.length + liveChunk29.length + liveChunk30.length + liveChunk31.length = 11592 := by
  simp [liveChunk0_length, liveChunk1_length, liveChunk2_length, liveChunk3_length, liveChunk4_length, liveChunk5_length, liveChunk6_length, liveChunk7_length, liveChunk8_length, liveChunk9_length, liveChunk10_length, liveChunk11_length, liveChunk12_length, liveChunk13_length, liveChunk14_length, liveChunk15_length, liveChunk16_length, liveChunk17_length, liveChunk18_length, liveChunk19_length, liveChunk20_length, liveChunk21_length, liveChunk22_length, liveChunk23_length, liveChunk24_length, liveChunk25_length, liveChunk26_length, liveChunk27_length, liveChunk28_length, liveChunk29_length, liveChunk30_length, liveChunk31_length]

theorem total_live_articles : liveChunk0.length + liveChunk1.length + liveChunk2.length + liveChunk3.length + liveChunk4.length + liveChunk5.length + liveChunk6.length + liveChunk7.length + liveChunk8.length + liveChunk9.length + liveChunk10.length + liveChunk11.length + liveChunk12.length + liveChunk13.length + liveChunk14.length + liveChunk15.length + liveChunk16.length + liveChunk17.length + liveChunk18.length + liveChunk19.length + liveChunk20.length + liveChunk21.length + liveChunk22.length + liveChunk23.length + liveChunk24.length + liveChunk25.length + liveChunk26.length + liveChunk27.length + liveChunk28.length + liveChunk29.length + liveChunk30.length + liveChunk31.length + liveAnnexes.length = 11602 := by
  simp [liveChunk0_length, liveChunk1_length, liveChunk2_length, liveChunk3_length, liveChunk4_length, liveChunk5_length, liveChunk6_length, liveChunk7_length, liveChunk8_length, liveChunk9_length, liveChunk10_length, liveChunk11_length, liveChunk12_length, liveChunk13_length, liveChunk14_length, liveChunk15_length, liveChunk16_length, liveChunk17_length, liveChunk18_length, liveChunk19_length, liveChunk20_length, liveChunk21_length, liveChunk22_length, liveChunk23_length, liveChunk24_length, liveChunk25_length, liveChunk26_length, liveChunk27_length, liveChunk28_length, liveChunk29_length, liveChunk30_length, liveChunk31_length, liveAnnexes_length]

theorem cdt_unique_matches_liveIdx : liveChunk0.length + liveChunk1.length + liveChunk2.length + liveChunk3.length + liveChunk4.length + liveChunk5.length + liveChunk6.length + liveChunk7.length + liveChunk8.length + liveChunk9.length + liveChunk10.length + liveChunk11.length + liveChunk12.length + liveChunk13.length + liveChunk14.length + liveChunk15.length + liveChunk16.length + liveChunk17.length + liveChunk18.length + liveChunk19.length + liveChunk20.length + liveChunk21.length + liveChunk22.length + liveChunk23.length + liveChunk24.length + liveChunk25.length + liveChunk26.length + liveChunk27.length + liveChunk28.length + liveChunk29.length + liveChunk30.length + liveChunk31.length + uniqueAnnexNums.length = liveIdx.countCode0 := by
  simp [liveChunk0_length, liveChunk1_length, liveChunk2_length, liveChunk3_length, liveChunk4_length, liveChunk5_length, liveChunk6_length, liveChunk7_length, liveChunk8_length, liveChunk9_length, liveChunk10_length, liveChunk11_length, liveChunk12_length, liveChunk13_length, liveChunk14_length, liveChunk15_length, liveChunk16_length, liveChunk17_length, liveChunk18_length, liveChunk19_length, liveChunk20_length, liveChunk21_length, liveChunk22_length, liveChunk23_length, liveChunk24_length, liveChunk25_length, liveChunk26_length, liveChunk27_length, liveChunk28_length, liveChunk29_length, liveChunk30_length, liveChunk31_length, uniqueAnnexNums_length, liveIdx_countCode0]

theorem total_n1_duplicates : (findAdjacentDuplicates liveChunk0).length + (findAdjacentDuplicates liveChunk1).length + (findAdjacentDuplicates liveChunk2).length + (findAdjacentDuplicates liveChunk3).length + (findAdjacentDuplicates liveChunk4).length + (findAdjacentDuplicates liveChunk5).length + (findAdjacentDuplicates liveChunk6).length + (findAdjacentDuplicates liveChunk7).length + (findAdjacentDuplicates liveChunk8).length + (findAdjacentDuplicates liveChunk9).length + (findAdjacentDuplicates liveChunk10).length + (findAdjacentDuplicates liveChunk11).length + (findAdjacentDuplicates liveChunk12).length + (findAdjacentDuplicates liveChunk13).length + (findAdjacentDuplicates liveChunk14).length + (findAdjacentDuplicates liveChunk15).length + (findAdjacentDuplicates liveChunk16).length + (findAdjacentDuplicates liveChunk17).length + (findAdjacentDuplicates liveChunk18).length + (findAdjacentDuplicates liveChunk19).length + (findAdjacentDuplicates liveChunk20).length + (findAdjacentDuplicates liveChunk21).length + (findAdjacentDuplicates liveChunk22).length + (findAdjacentDuplicates liveChunk23).length + (findAdjacentDuplicates liveChunk24).length + (findAdjacentDuplicates liveChunk25).length + (findAdjacentDuplicates liveChunk26).length + (findAdjacentDuplicates liveChunk27).length + (findAdjacentDuplicates liveChunk28).length + (findAdjacentDuplicates liveChunk29).length + (findAdjacentDuplicates liveChunk30).length + (findAdjacentDuplicates liveChunk31).length = 0 := by
  simp [liveChunk0_n1_empty, liveChunk1_n1_empty, liveChunk2_n1_empty, liveChunk3_n1_empty, liveChunk4_n1_empty, liveChunk5_n1_empty, liveChunk6_n1_empty, liveChunk7_n1_empty, liveChunk8_n1_empty, liveChunk9_n1_empty, liveChunk10_n1_empty, liveChunk11_n1_empty, liveChunk12_n1_empty, liveChunk13_n1_empty, liveChunk14_n1_empty, liveChunk15_n1_empty, liveChunk16_n1_empty, liveChunk17_n1_empty, liveChunk18_n1_empty, liveChunk19_n1_empty, liveChunk20_n1_empty, liveChunk21_n1_empty, liveChunk22_n1_empty, liveChunk23_n1_empty, liveChunk24_n1_empty, liveChunk25_n1_empty, liveChunk26_n1_empty, liveChunk27_n1_empty, liveChunk28_n1_empty, liveChunk29_n1_empty, liveChunk30_n1_empty, liveChunk31_n1_empty]

end CodeDuTravail.Structure
