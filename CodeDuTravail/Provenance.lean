import CodeDuTravail.Kernel

namespace CodeDuTravail.Provenance

def snapshotDate : String := "2026-12-10"
def cdtCodeId : String := "LEGITEXT000006072050"
def lastIncrement : String := "LEGI_20261209-215857.tar.gz"

def sourceFiles : List SourceFile := [
  { name := "Freemium_legi_global_20261108-140000.tar.gz", sizeBytes := 1260809118, sha256 := "90c9dc4a0a362943eef055881f00a727ac5d5f08fb9b4ec472e9da6da572bda2" },
  { name := "LEGI_20261108-210452.tar.gz", sizeBytes := 554146, sha256 := "43b7f7726c232e5ad6088f297ce8cf915633ad87281f29af4b8d975bd2a837e5" },
  { name := "LEGI_20261109-212854.tar.gz", sizeBytes := 2889690, sha256 := "b1ed8ae19727e8dd5793d00f018e891db4928bedf61bde9b90faf16ecf27070f" },
  { name := "LEGI_20261110-213159.tar.gz", sizeBytes := 6939368, sha256 := "7a8c8a2fb109f33bd6c7dab5ffc9769becd51693aefc080b45ffbf307ae34cd9" },
  { name := "LEGI_20261111-211545.tar.gz", sizeBytes := 1474817, sha256 := "7fec19a8d5d18e6d8d3ed831fc2c3eaec5d33db11f931541481b597579ec8539" },
  { name := "LEGI_20261112-210355.tar.gz", sizeBytes := 1441412, sha256 := "5ebdc1df108f747e75d7abf2f2aa284c492c398ea3bfb501057a45286bb3411c" },
  { name := "LEGI_20261113-215108.tar.gz", sizeBytes := 6463807, sha256 := "dad9a39105d58d9faea3153ea02e828255b4c5324f9e4221187e637ebb2b970b" },
  { name := "LEGI_20261114-210430.tar.gz", sizeBytes := 737687, sha256 := "8222412a7f24f6f9f62178785c5a1a8fb6cdc674ba2ce9b3a3395e3c91b8b916" },
  { name := "LEGI_20261115-205552.tar.gz", sizeBytes := 1814064, sha256 := "c00eb0c3fccca6779fb66b2e6f91fc25032c04892b37d4e71fd82b8a903e5686" },
  { name := "LEGI_20261116-104909.tar.gz", sizeBytes := 3161, sha256 := "5326caac1a7cfb22fa3bc81c2dad4efec65ae9d5f3bfec8869e077501e52359e" },
  { name := "LEGI_20261116-212357.tar.gz", sizeBytes := 5572267, sha256 := "f0937ab12111eea7eae52f5f4bd5c88707d90b93e86684eea4dac8d8074d1296" },
  { name := "LEGI_20261117-212708.tar.gz", sizeBytes := 7273248, sha256 := "4b4f8310164a307d7bd9ea7406260ab2d014c30a7488e2e4651ab4839c0658e6" },
  { name := "LEGI_20261118-214555.tar.gz", sizeBytes := 4260228, sha256 := "dd8714e5ce638550358a02583711ac95d8b86fac80d0e61196cb2b6069c774e7" },
  { name := "LEGI_20261119-214726.tar.gz", sizeBytes := 4551603, sha256 := "9975590ada1a7c495213d8638bd4a2c1359a59bc3f5febde918c0586f4679179" },
  { name := "LEGI_20261120-222218.tar.gz", sizeBytes := 14663849, sha256 := "a83f756d2c6b6850afe6bf58e645fb53c1a920651d8f2a31d1befaa4c3748d32" },
  { name := "LEGI_20261121-212437.tar.gz", sizeBytes := 1603517, sha256 := "acf12e52a1d580f88eff2760ebeda749bf25a0e27180b23b1ce691b9d477c921" },
  { name := "LEGI_20261122-205652.tar.gz", sizeBytes := 609176, sha256 := "f2d283668adfa0503194e6d431373424c0f02aeb96a8e701de66da6b3761472e" },
  { name := "LEGI_20261123-101912.tar.gz", sizeBytes := 9736, sha256 := "8daecca70ba1b4e22d0a95c646414ca26e25168ec2fabb49ee92dbeb42e056d8" },
  { name := "LEGI_20261123-213608.tar.gz", sizeBytes := 5445751, sha256 := "64c91089575952ca298256d63e59bb9a2017b5f8ce6b5272ef97f506d466d7aa" },
  { name := "LEGI_20261124-221545.tar.gz", sizeBytes := 13601648, sha256 := "48367a251f52d5dbc3e988904ed5ba094ccc157252b289ee6a30e35cc438bb55" },
  { name := "LEGI_20261125-221117.tar.gz", sizeBytes := 7246845, sha256 := "c00e7a0472e331bf063f1ceac5b7eec2506dad25da57b14fb0ad53c621d0ed9c" },
  { name := "LEGI_20261126-215653.tar.gz", sizeBytes := 3452444, sha256 := "3cecec91f1181294d92f17b95df6185afd95192760d74080eb39ac754c48a1e7" },
  { name := "LEGI_20261127-214834.tar.gz", sizeBytes := 11975640, sha256 := "890bd08896e4acc468e0f2c70be678b7167f37f28fb01a9558ef5a90a6756dbe" },
  { name := "LEGI_20261128-212330.tar.gz", sizeBytes := 1748862, sha256 := "0cadae47a86d0c665c942d45fb48013451087e988ed9e24a579f6d980ec8434a" },
  { name := "LEGI_20261129-205037.tar.gz", sizeBytes := 522509, sha256 := "a8f9fa710ed07806cc1d92486e1d63654e871cce99e7854474660edc983bcca7" },
  { name := "LEGI_20261130-101410.tar.gz", sizeBytes := 3156, sha256 := "17e12a9e973c9810f71194f329b4bbe1e456038ec1d4400ddb238b4bd9fdd9bc" },
  { name := "LEGI_20261130-213442.tar.gz", sizeBytes := 2914199, sha256 := "8cac5c6e752cbad330cec4a630fd9a7b5b6d1747f6e86c9b190d614a645cbf87" },
  { name := "LEGI_20261201-220211.tar.gz", sizeBytes := 16838610, sha256 := "bd3c5fdcb31ce7ce7a51a125e256e5308c7f18a53d0ce77b113acb7bab4be762" },
  { name := "LEGI_20261202-212925.tar.gz", sizeBytes := 2492258, sha256 := "87a9106f98f0159f591aac30435647ad3cc938b4e89f60cbaa47cd377a998dca" },
  { name := "LEGI_20261203-215001.tar.gz", sizeBytes := 5986093, sha256 := "db5ff7e1af561cce38b9d8cfbc15364f731aaa1cebbed7ba02d78a75f9f4fd04" },
  { name := "LEGI_20261204-215915.tar.gz", sizeBytes := 12430106, sha256 := "4fbf8b02a9f1e6a636d3550fd0d3b63a6c4fa7f4ff23f47ce4d106b375be9832" },
  { name := "LEGI_20261205-212714.tar.gz", sizeBytes := 1798587, sha256 := "cd4385d209e68a70470d5d9a192ba6fa75d20d252bec2ae254d92fa0a12363bd" },
  { name := "LEGI_20261206-205548.tar.gz", sizeBytes := 728968, sha256 := "9acc3e8750e139b66592be1d85391aca76e8db411c97318f524259f64a7d1119" },
  { name := "LEGI_20261207-212957.tar.gz", sizeBytes := 19168655, sha256 := "838ef95c223bd8c850bb87c3841e71fa10c3f47cc861c9feb43a00c1eb3ed592" },
  { name := "LEGI_20261208-215442.tar.gz", sizeBytes := 21029514, sha256 := "560f45c9d27b0341c265e2eb9a6c520f7c81264aca8a684f053df90230e4da42" },
  { name := "LEGI_20261209-215857.tar.gz", sizeBytes := 8785549, sha256 := "62892e97054596daa04c60941bfb171793550da48c565bbd22a5c9dd4edcc6c1" }
]

theorem sourceFiles_count : sourceFiles.length = 36 := by decide

def codeTable : List (Nat × String × String) := [
  (0, "LEGITEXT000006072050", "Code du travail"),
  (1, "LEGITEXT000005634379", "Code de commerce"),
  (2, "LEGITEXT000006069414", "Code de la propriété intellectuelle"),
  (3, "LEGITEXT000006069565", "Code de la consommation"),
  (4, "LEGITEXT000006069569", "Code général des impôts, annexe II, CGIANII"),
  (5, "LEGITEXT000006069577", "Code général des impôts, CGI"),
  (6, "LEGITEXT000006069583", "Livre des procédures fiscales"),
  (7, "LEGITEXT000006070158", "Code de l'entrée et du séjour des étrangers et du droit d'asile"),
  (8, "LEGITEXT000006070239", "Code électoral"),
  (9, "LEGITEXT000006070302", "Code des pensions civiles et militaires de retraite"),
  (10, "LEGITEXT000006070633", "Code général des collectivités territoriales"),
  (11, "LEGITEXT000006070716", "Code de procédure civile"),
  (12, "LEGITEXT000006070719", "Code pénal"),
  (13, "LEGITEXT000006070721", "Code civil"),
  (14, "LEGITEXT000006070933", "Code de justice administrative"),
  (15, "LEGITEXT000006070987", "Code des postes et des communications électroniques"),
  (16, "LEGITEXT000006071154", "Code de procédure pénale"),
  (17, "LEGITEXT000006071164", "Code de l'organisation judiciaire"),
  (18, "LEGITEXT000006071190", "Code de la recherche"),
  (19, "LEGITEXT000006071191", "Code de l'éducation"),
  (20, "LEGITEXT000006071307", "Code de la défense"),
  (21, "LEGITEXT000006071318", "Code du sport"),
  (22, "LEGITEXT000006071335", "Code du service national"),
  (23, "LEGITEXT000006071367", "Code rural et de la pêche maritime"),
  (24, "LEGITEXT000006071570", "Code des douanes"),
  (25, "LEGITEXT000006072026", "Code monétaire et financier"),
  (26, "LEGITEXT000006072051", "Code du travail maritime"),
  (27, "LEGITEXT000006072665", "Code de la santé publique"),
  (28, "LEGITEXT000006073189", "Code de la sécurité sociale"),
  (29, "LEGITEXT000006073984", "Code des assurances"),
  (30, "LEGITEXT000006074066", "Code des pensions de retraite des marins français du commerce, de pêche ou de plaisance"),
  (31, "LEGITEXT000006074067", "Code de la mutualité"),
  (32, "LEGITEXT000006074068", "Code des pensions militaires d'invalidité et des victimes de guerre"),
  (33, "LEGITEXT000006074069", "Code de l'action sociale et des familles"),
  (34, "LEGITEXT000006074073", "Code du tourisme"),
  (35, "LEGITEXT000006074075", "Code de l'urbanisme"),
  (36, "LEGITEXT000006074096", "Code de la construction et de l'habitation"),
  (37, "LEGITEXT000006074220", "Code de l'environnement"),
  (38, "LEGITEXT000006074228", "Code de la route"),
  (39, "LEGITEXT000006074234", "Code de l'aviation civile"),
  (40, "LEGITEXT000006074237", "Code du domaine public fluvial et de la navigation intérieure"),
  (41, "LEGITEXT000006075116", "Code de l'artisanat"),
  (42, "LEGITEXT000020908868", "Code du cinéma et de l'image animée"),
  (43, "LEGITEXT000023086525", "Code des transports"),
  (44, "LEGITEXT000023501962", "Code minier"),
  (45, "LEGITEXT000025024948", "Code des procédures civiles d'exécution"),
  (46, "LEGITEXT000025503132", "Code de la sécurité intérieure"),
  (47, "LEGITEXT000031366350", "Code des relations entre le public et l'administration"),
  (48, "LEGITEXT000037701019", "Code de la commande publique"),
  (49, "LEGITEXT000044416551", "Code général de la fonction publique"),
  (50, "LEGITEXT000044595989", "Code des impositions sur les biens et services"),
  (51, "LEGITEXT000045476241", "Code pénitentiaire")
]

theorem codeTable_count : codeTable.length = 52 := by decide

end CodeDuTravail.Provenance
