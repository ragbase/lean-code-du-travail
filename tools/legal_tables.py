"""
Reviewed legal tables used by tools/analyze.py to give each unresolved reference a class.

These tables change CLASSES only (Python rules, reviewed by hand). They never change the Lean-checked lookup
statuses (R0/R1/R2/R3). Every entry quotes the official text it relies on (Journal officiel or Légifrance
consolidated version), so a reader can check it. Review notes: review/LEGAL_REVIEW.md.

How a redirect clause applies to one reference (all conditions):
  1. the cited target matches one of the clause's target sets (code, number pattern or list, and the end date
     of the target's last version, which is the date the clause's text repealed it);
  2. the citing provision has the nature the clause names: "legislative" (L, LO articles), "regulatory"
     (R, D articles) or "any";
  3. the reference was already in the citing text when the clause took effect: the first version of the
     source article, in the unbroken run of versions that contain the cited number, starts on or before
     the clause's effective date. A reference written later is a new drafting fault; the clause does not
     reach it.
"""
from __future__ import annotations

CDT = "LEGITEXT000006072050"

# ---------------------------------------------------------------------------------------------------------------
# Redirect clauses ("les références ... sont remplacées par les références aux dispositions correspondantes ...")
# ---------------------------------------------------------------------------------------------------------------
REDIRECT_CLAUSES: list[dict] = [
    {
        "id": "ord-2007-329-art3",
        "name": "Ordonnance n° 2007-329, art. 3",
        "jorf": "JORFTEXT000000465978",
        "quote": (
            "Les références contenues dans les dispositions de nature législative à des dispositions abrogées par "
            "la présente ordonnance sont remplacées par les références aux dispositions correspondantes du code "
            "du travail."
        ),
        "citing_nature": "legislative",
        "effective": "2008-05-01",
        "targets": [
            # Old legislative part, repealed by art. 12 I ("sous réserve de l'article 13") on 1 May 2008.
            {"code_id": CDT, "num_regex": r"^L\d{3}(?:-|$)", "end_prefix": "2008-05-01"},
            # Art. 12 III: "Sont abrogés l'article R. 250-1 et les deux premiers alinéas de l'article R. 250-2".
            {"code_id": CDT, "nums": ["R250-1", "R250-2"], "end_prefix": "2008-05-01"},
        ],
    },
    {
        "id": "decret-2008-244-art3",
        "name": "Décret n° 2008-244, art. 3",
        "jorf": "JORFTEXT000018254394",
        "quote": (
            "Les références contenues dans des dispositions de nature réglementaire à des dispositions abrogées par "
            "l'article 9 du présent décret sont remplacées par des références aux dispositions correspondantes du "
            "code du travail."
        ),
        "citing_nature": "regulatory",
        "effective": "2008-05-01",
        "targets": [
            # Old regulatory part, repealed by art. 9 on 1 May 2008.
            {"code_id": CDT, "num_regex": r"^[RD]\d{3}(?:-|$)", "end_prefix": "2008-05-01"},
            # Art. 10 7°: "Les articles R. 351-15-1 à R. 351-15-4 et R. 351-36-1 sont maintenus en vigueur jusqu'au
            # 31 décembre 2008" (repealed by art. 9 with a deferred date).
            {"code_id": CDT, "num_regex": r"^R351-(?:15-[1-4]|36-1)$", "end_prefix": "2008-12-31"},
        ],
    },
    {
        "id": "ord-2010-1307-art3",
        "name": "Ordonnance n° 2010-1307, art. 3",
        "jorf": "JORFTEXT000022990793",
        "quote": (
            "Les références à des dispositions abrogées par les articles 7 et 8 de la présente ordonnance sont "
            "remplacées par les références aux dispositions correspondantes du code des transports."
        ),
        "citing_nature": "any",
        "effective": "2010-12-01",
        "targets": [
            # Art. 7 9°: old Code du travail L. 742-1 to L. 743-2 and other old articles (repealed 2010-12-01).
            {"code_id": CDT, "num_regex": r"^L\d{3}(?:-|$)", "end_prefix": "2010-12-01"},
            # Art. 7 16°: Code du travail maritime; 2°: Code du domaine public fluvial et de la navigation intérieure;
            # 6°: legislative part of the Code des pensions de retraite des marins.
            {"code_id": "LEGITEXT000006072051", "num_regex": r".", "end_prefix": "2010-12-01"},
            {"code_id": "LEGITEXT000006074237", "num_regex": r".", "end_prefix": "2010-12-01"},
            {"code_id": "LEGITEXT000006074066", "num_regex": r"^L", "end_prefix": "2010-12-01"},
        ],
    },
    {
        "id": "ord-2011-91-art3",
        "name": "Ordonnance n° 2011-91, art. 3",
        "jorf": "JORFTEXT000023478661",
        "quote": (
            "Les références à des dispositions abrogées par l'article 17 de la présente ordonnance sont remplacées "
            "par les références aux dispositions correspondantes du code minier."
        ),
        "citing_nature": "any",
        "effective": "2011-03-01",
        # Art. 17 I: the old code minier (articles without L/R prefix), repealed 2011-03-01.
        "targets": [{"code_id": "LEGITEXT000023501962", "num_regex": r"^\d", "end_prefix": "2011-03-01"}],
    },
    {
        "id": "decret-2016-1903-art3",
        "name": "Décret n° 2016-1903, art. 3",
        "jorf": "JORFTEXT000033719487",
        "quote": (
            "Les références contenues dans des dispositions de nature réglementaire à des dispositions abrogées par "
            "les articles 5 et 6 de l'ordonnance du 28 décembre 2015 susvisée ou par les articles 4 et 6 du présent "
            "décret sont remplacées par les références aux dispositions correspondantes du code des pensions "
            "militaires d'invalidité et des victimes de guerre ..."
        ),
        "citing_nature": "regulatory",
        "effective": "2017-01-01",
        # Art. 4: the old regulatory part of the CPMIVG, repealed 2017-01-01.
        "targets": [{"code_id": "LEGITEXT000006074068", "num_regex": r"^[RDA]", "end_prefix": "2017-01-01"}],
    },
    {
        "id": "ord-2020-1733-art3",
        "name": "Ordonnance n° 2020-1733, art. 3",
        "jorf": "JORFTEXT000042754770",
        "quote": (
            "Les références à des dispositions abrogées par la présente ordonnance sont remplacées par les références "
            "aux dispositions correspondantes du code de l'entrée et du séjour des étrangers et du droit d'asile dans "
            "sa rédaction annexée à la présente ordonnance."
        ),
        "citing_nature": "any",
        "effective": "2021-05-01",
        # Art. 1: the old legislative part of the CESEDA, replaced on 2021-05-01.
        "targets": [{"code_id": "LEGITEXT000006070158", "num_regex": r"^L", "end_prefix": "2021-05-01"}],
    },
    {
        "id": "decret-2021-872-art3",
        "name": "Décret n° 2021-872, art. 3",
        "jorf": "JORFTEXT000043808633",
        "quote": (
            "Sous réserve des dispositions des articles 7 et 8, les références à des dispositions abrogées par le "
            "présent décret et par l'ordonnance du 29 janvier 2020 susvisée contenues dans des dispositions de nature "
            "réglementaire sont remplacées par les références aux dispositions correspondantes du code de la "
            "construction et de l'habitation."
        ),
        "citing_nature": "regulatory",
        "effective": "2021-07-01",
        # Art. 1: the old Livre Ier of the CCH, regulatory part (R111-45 and others), repealed 2021-07-01.
        "targets": [{"code_id": "LEGITEXT000006074096", "num_regex": r"^[RD]1\d\d", "end_prefix": "2021-07-01"}],
    },
    {
        "id": "ord-2023-208-art2",
        "name": "Ordonnance n° 2023-208, art. 2",
        "jorf": "JORFTEXT000047358025",
        "quote": (
            "Les références à des dispositions abrogées par l'article 5 de la présente ordonnance sont remplacées par "
            "des références aux dispositions correspondantes du code de l'artisanat, dans sa rédaction annexée à la "
            "présente ordonnance."
        ),
        "citing_nature": "any",
        "effective": "2023-07-01",
        # Art. 5 I: "Les dispositions de nature législative du code de l'artisanat, dans leur rédaction antérieure".
        "targets": [{"code_id": "LEGITEXT000006075116", "num_regex": r"^\d", "end_prefix": "2023-07-01"}],
    },
    {
        "id": "decret-2023-1008-art3",
        "name": "Décret n° 2023-1008, art. 3",
        "jorf": "JORFTEXT000048313483",
        "quote": (
            "Les références à des dispositions abrogées par le présent décret contenues dans des dispositions de nature "
            "réglementaire sont remplacées par les références aux dispositions correspondantes de la sixième partie "
            "réglementaire du code des transports dans sa rédaction annexée au présent décret."
        ),
        "citing_nature": "regulatory",
        "effective": "2023-11-01",
        # Art. 5 1°: the regulatory part of the Code de l'aviation civile (except R. 611-3 to R. 611-6).
        "targets": [{"code_id": "LEGITEXT000006074234", "num_regex": r"^(?!R611-[3-6]$)[RD]", "end_prefix": "2023-11-01"}],
    },
    {
        "id": "ord-2006-346-art54",
        "name": "Ordonnance n° 2006-346, art. 54",
        "jorf": "JORFTEXT000000639090",
        "quote": (
            "Dans toutes les dispositions législatives et réglementaires en vigueur [...], la référence aux articles du "
            "code civil qui font l'objet d'une nouvelle numérotation par la présente ordonnance s'entend des "
            "références aux nouveaux numéros résultant de celle-ci."
        ),
        "citing_nature": "any",
        # "en vigueur": provisions in force when the renumbering took effect (old numbers end 2006-03-24 in LEGI).
        "effective": "2006-03-24",
        "targets": [{"code_id": "LEGITEXT000006070721", "num_regex": r"^2\d{3}", "end_prefix": "2006-03-24"}],
    },
    {
        "id": "decret-2008-522-art2",
        "name": "Décret n° 2008-522, art. 2",
        "jorf": "JORFTEXT000018897680",
        "quote": (
            "Dans tous les textes législatifs ou réglementaires, les références à des dispositions abrogées par "
            "l'article 1er sont remplacées par les références correspondantes du code de commerce, du code de "
            "l'organisation judiciaire, du code de procédure pénale, du code de la propriété intellectuelle, du code "
            "rural et du code de procédure civile issues du présent décret."
        ),
        "citing_nature": "any",
        "effective": "2008-06-05",
        # Art. 1: the old books I to IX of the regulatory part of the Code de l'organisation judiciaire.
        "targets": [{"code_id": "LEGITEXT000006071164", "num_regex": r"^[RD]", "end_prefix": "2008-06-05"}],
    },
]

# ---------------------------------------------------------------------------------------------------------------
# Old-code articles that the official data shows in force, but that no keep clause keeps (or whose kept part
# was repealed later). References in them are classed `source_not_in_force` (a DILA state error, not a fault).
# Key: article number in the "Partie ... ancienne". Value: the official basis.
# ---------------------------------------------------------------------------------------------------------------
SOURCE_NOT_IN_FORCE: dict[str, str] = {
    "L143-11-4": "Not listed in Ord. 2007-329 art. 13 (any version); repealed on 2008-05-01 by art. 12 I. Loi 2008-126 art. 5 changed the old article with effect after that date; art. 17 of the same law put the change in the new code.",
    "L212-4-4": "Ord. 2007-329 art. 13 4° kept only 'la deuxième phrase du troisième alinéa'; Ord. 2010-1307 art. 7 9° repealed that sentence on 2010-12-01.",
    "L221-1": "Ord. 2007-329 art. 13 8° kept only 'le second alinéa'; Ord. 2010-1307 art. 7 9° repealed it on 2010-12-01.",
    "L320-4": "Not listed in Ord. 2007-329 art. 13 (any version); created by Loi 2007-1786 art. 16 IV after the ordinance was published and repealed with the old code on 2008-05-01 (art. 12 I covers 'les textes qui l'ont complétée ou modifiée').",
    "L321-4-2": "Not listed in Ord. 2007-329 art. 13 (any version, only 9° L. 321-13); repealed on 2008-05-01 by art. 12 I.",
    "L351-14": "Not listed in Ord. 2007-329 art. 13 (only 13° L. 351-13); repealed on 2008-05-01 by art. 12 I.",
    "L351-5-1": "Not listed in Ord. 2007-329 art. 13 (only 13° L. 351-13); created by Loi 2008-126 art. 5 with deferred effect; art. 17 put the rule in the new code (L5422-16).",
    "L351-8": "Not listed in Ord. 2007-329 art. 13 (only 13° L. 351-13); repealed on 2008-05-01 by art. 12 I.",
    "L143-11-6": "Not listed in Ord. 2007-329 art. 13 (any version; only L. 143-11-7 and L. 143-11-9 are kept, for seafarers); repealed on 2008-05-01 by art. 12 I.",
    "L321-13": "Loi 2006-1770 art. 50 II: 'Les articles L. 321-13 et L. 353-2 du code du travail sont abrogés à compter du 1er janvier 2008.' Ord. 2007-329 art. 13 9° only shields it from the codification repeal and cannot revive it on 2008-05-01.",
    "L351-6": "Not listed in Ord. 2007-329 art. 13 (any version); repealed on 2008-05-01 by art. 12 I. The 2011 version is Loi 2008-126 art. 5, which took effect after the repeal.",
    "L742-1-1": "Ord. 2007-329 art. 13 18° kept only its II to IV; Ord. 2010-1307 art. 7 9° repealed them and art. 8 1° confirmed the repeal of the I, on 2010-12-01.",
    "L812-1": "Ord. 2007-329 art. 13 20° kept only 'le douzième alinéa' ('Les modalités de gestion et de répartition de ce versement unique ...'), which cites no Code du travail article; every reference here sits in an alinéa repealed on 2008-05-01 by art. 12 I.",
    "L981-4": "Ord. 2007-329 art. 13 22° kept only 'le deuxième alinéa'; Ord. 2010-1307 art. 7 9° repealed it on 2010-12-01. The text the official data shows in force is the first alinéa, repealed on 2008-05-01.",
    "R364-2": "Décret 2008-244 art. 10 5° kept it only 'en tant qu'il s'applique aux infractions aux dispositions de l'article R. 342-12'; Décret 2010-389 art. 15 repealed that part and deleted 5° on 2010-04-22.",
}

# ---------------------------------------------------------------------------------------------------------------
# Row-level decisions that the rules above cannot take (for example a partly kept old-code article where only
# one paragraph is in force). Key: (source_legiarti, target_code_id, target_num). Value: (class, basis).
# ---------------------------------------------------------------------------------------------------------------
ROW_OVERRIDES: dict[tuple[str, str, str], tuple[str, str]] = {
    # Dead after the redirect: the clause sends the reference to an article that is itself repealed today.
    ("LEGIARTI000018519010", "LEGITEXT000006072051", "15-1"): (
        "confirmed_fault",
        "Ord. 2010-1307 art. 3 redirects it to Code des transports L. 5542-6, but Loi 2019-1428 art. 135 repealed "
        "L. 5542-6 on 2019-12-27 with no redirect clause: dead after the redirect.",
    ),
    ("LEGIARTI000041541598", "LEGITEXT000006074068", "D526"): (
        "confirmed_fault",
        "Décret 2016-1903 art. 3 redirects it to CPMIVG D. 614-2, but Décret 2018-894 art. 4 repealed D. 614-2 with "
        "no redirect clause: dead after the redirect.",
    ),
    # Found by the round-3 sweep of all 48 redirected rows (official CONCORDE links followed to today).
    ("LEGIARTI000006651052", CDT, "L435-1"): (
        "confirmed_fault",
        "Ord. 2007-329 art. 3 redirects it to L. 2327-1, L. 2327-12 and L. 2327-18 (comité central d'entreprise), but "
        "Ord. 2017-1386 art. 1 repealed them on 2018-01-01 with no redirect clause: dead after the redirect.",
    ),
    ("LEGIARTI000006651052", CDT, "L435-4"): (
        "confirmed_fault",
        "Ord. 2007-329 art. 3 redirects it to L. 2327-3 to L. 2327-14 (comité central d'entreprise), but "
        "Ord. 2017-1386 art. 1 repealed them on 2018-01-01 with no redirect clause: dead after the redirect.",
    ),
    # Partly kept old-code article: the part that holds this reference is repealed.
    ("LEGIARTI000006646600", CDT, "L148-1"): (
        "source_not_in_force",
        "Ord. 2007-329 art. 13 3° keeps 'l'article L. 154-3, en tant qu'il s'applique aux infractions aux dispositions' "
        "of L. 148-2 and L. 148-3 only; the penalty for L. 148-1 was repealed on 2008-05-01 by art. 12 I.",
    ),
    # DILA data error: the whole target is shown deferred, but only parts of it are.
    ("LEGIARTI000055060582", CDT, "R6323-18-11-1"): (
        "not_yet_in_force",
        "Partly: Décret 2026-1027 art. 2 I defers only the 2° and 5° of R. 6323-18-11-1 to 2027-01-01. The 1° and 3° "
        "cited here are in force since 2026-11-06; the official data shows the whole article deferred.",
    ),
}

# ---------------------------------------------------------------------------------------------------------------
# Deferred amendments. Rule (c) asks whether the reference was in the citing text when the clause took effect. The
# local data dates a version by its entry into force; an amendment enacted before the clause but in force after it
# was already in the law. Key: (source article number, start date of the first version that holds the reference).
# Value: (date the amending text was enacted, basis). Found by the round-3 sweep of every row refused on date.
# ---------------------------------------------------------------------------------------------------------------
ENACTED_BEFORE_START: dict[tuple[str, str], tuple[str, str]] = {
    ("L143-11-7", "2012-01-01"): (
        "2008-02-13",
        "Loi n° 2008-126 du 13 février 2008, art. 14 II 3° c), wrote this wording with deferred effect ('au plus tard "
        "le 1er janvier 2012'), before Ord. 2007-329 art. 3 took effect on 2008-05-01.",
    ),
}

# ---------------------------------------------------------------------------------------------------------------
# General substitution clauses for renamed bodies (O1). A row is covered when its subkind is listed, the
# source nature is in scope, and the old name was already in the source text when the clause took effect.
# ---------------------------------------------------------------------------------------------------------------
O1_SUBSTITUTION_CLAUSES: list[dict] = [
    {
        "name": "Décret n° 2020-1545, art. 28 X",
        "quote": (
            "Dans l'ensemble des dispositions réglementaires en vigueur, à l'exception de l'article 14-1 du décret du "
            "20 août 2003 susvisé, les références : 1° Aux directions régionales des entreprises, de la concurrence, de "
            "la consommation, du travail et de l'emploi [...] et à leurs directeurs, sont remplacées par des "
            "références, respectivement, aux directions régionales de l'économie, de l'emploi, du travail et des "
            "solidarités et à leurs directeurs ;"
        ),
        "subkinds": ["O1_direccte"],
        "scope": "regulatory",
        "effective": "2021-04-01",
    },
    # Targeted amendments that name the alinéa; the consolidated text missed them (DILA consolidation errors).
    {
        "name": "Décret n° 2024-606, art. 8 1° (amends this alinéa by name; the consolidated text missed it)",
        "quote": (
            "au I et aux premier alinéa et 1° du II de l'article R. 1235-2 [...] les mots : « Pôle emploi » sont "
            "remplacés par les mots : « l'opérateur France Travail »"
        ),
        "subkinds": ["O1_pole_emploi"],
        "scope": "any",
        "effective": "2024-07-01",
        "sources": ["R1235-2"],
    },
    {
        "name": "Décret n° 2018-1332, art. 3 II 2° ('les deux occurrences'; the consolidated text missed the second)",
        "quote": (
            "A l'article R. 6341-22, les deux occurrences des mots : « congé individuel de formation » sont remplacées "
            "par les mots : « congé de transition professionnelle » et la référence : « R. 6322-10 » est remplacée par "
            "la référence : « R. 6323-10-3 »."
        ),
        "subkinds": ["O1_cif"],
        "scope": "any",
        "effective": "2019-01-01",
        "sources": ["R6341-22"],
    },
]


def citing_nature(src_num: str) -> str:
    """L and LO articles are legislative; R, D (and R*, D*) articles are regulatory."""
    s = (src_num or "").upper()
    if s.startswith("L"):
        return "legislative"
    if s.startswith(("R", "D")):
        return "regulatory"
    return "unknown"
