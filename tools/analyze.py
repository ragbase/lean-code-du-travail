#!/usr/bin/env python3
"""
Analyze the official DILA LEGI Code du travail (LEGITEXT000006072050) + all-codes index.

Extracts:
  - Live and historical article indexes for Code du travail and all 110 other codes
  - Prose references (single, lists, ranges; internal, cross-code, anaphoric)
  - References to laws, decrees, ordinances, and other instruments (recorded & counted)
  - Cross-check with DILA LEGI structured LIENS (CITATION, sens=source)
  - Faults, by kind:
      R0 (not yet in force), R1 (missing), R1_typography, R2 (repealed/inactive),
      R3 (wrong_level / wrong_code / ambiguous_code),
      N1 (duplicate live article number),
      O1 (outdated institution/scheme names in live text),
      D1 (decree coherence: live L calling for a decree with no live R/D in same chapter).

Outputs intermediate analysis JSON in data/analysis.json.gz for Lean generation,
precision audit, and final results export.
"""

from __future__ import annotations

import gzip
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date, timedelta
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from legal_tables import (
    O1_SUBSTITUTION_CLAUSES,
    REDIRECT_CLAUSES,
    ROW_OVERRIDES,
    REPLACEMENT_OVERRIDES,
    O1_ROW_OVERRIDES,
    ENACTED_BEFORE_START,
    SOURCE_NOT_IN_FORCE,
    citing_nature,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CDT_CODE_ID = "LEGITEXT000006072050"
SNAPSHOT_DATE = "2026-12-10"

LIVE_ETATS = {"VIGUEUR", "ABROGE_DIFF"}
EXCLUDED_ETATS = {"ANNULE", "MODIFIE_MORT_NE"}
INACTIVE_PRIORITY = [
    "ABROGE",
    "TRANSFERE",
    "PERIME",
    "ANNULE",
    "DISJOINT",
    "MODIFIE",
    "MODIFIE_MORT_NE",
    "VIGUEUR_DIFF",
]


def is_version_live_at(etat: str, date_debut: str, date_fin: str, day: str = SNAPSHOT_DATE) -> bool:
    """Decide 'in force at day T' by dates: date_debut <= T < date_fin and etat not in {ANNULE, MODIFIE_MORT_NE}."""
    if etat in EXCLUDED_ETATS:
        return False
    if not date_fin:
        return etat in LIVE_ETATS and (not date_debut or date_debut <= day)
    return (not date_debut or date_debut <= day) and (day < date_fin)


def is_version_future_at(etat: str, date_debut: str, day: str = SNAPSHOT_DATE) -> bool:
    """Future-dated version (starts strictly after T, e.g. VIGUEUR_DIFF)."""
    if etat in EXCLUDED_ETATS:
        return False
    return bool(date_debut and date_debut > day)


def select_live_cdt_articles(cdt_articles: list[dict[str, Any]], day: str = SNAPSHOT_DATE) -> list[dict[str, Any]]:
    """
    Return all Code du travail article versions in force at `day` by the date rule.
    When a stale MODIFIE version has an unclosed date_fin ('2999-01-01') next to a live
    VIGUEUR/ABROGE_DIFF version in the same (section_path, num) (e.g. R5221-22), keep the
    VIGUEUR/ABROGE_DIFF version.
    """
    candidates = [
        a for a in cdt_articles
        if is_version_live_at(a["etat"], a["date_debut"], a["date_fin"], day)
    ]
    by_slot: dict[tuple[tuple[str, ...], str], list[dict[str, Any]]] = defaultdict(list)
    for a in candidates:
        by_slot[(tuple(a["section_path"]), norm_num(a["num"]))].append(a)
    selected: list[dict[str, Any]] = []
    for _slot, grp in by_slot.items():
        if len(grp) == 1:
            selected.append(grp[0])
        else:
            vig_grp = [x for x in grp if x["etat"] in LIVE_ETATS]
            if vig_grp:
                selected.extend(vig_grp)
            else:
                # Keep latest date_debut if multiple non-VIGUEUR versions overlap
                grp.sort(key=lambda x: (x["date_debut"], x["id"]))
                selected.append(grp[-1])
    selected.sort(key=lambda a: (norm_num(a["num"]), a["id"]))
    return selected


def _near_dates(iso_date: str, window_days: int = 2) -> list[str]:
    try:
        y, m, d = (int(x) for x in iso_date.split("-"))
        base = date(y, m, d)
    except Exception:
        return [iso_date] if iso_date else []
    return [(base + timedelta(days=delta)).isoformat() for delta in range(-window_days, window_days + 1)]


def build_transfer_replacements(
    cdt_articles: list[dict[str, Any]],
    codes_data: dict[str, Any],
    live_by_code: dict[str, set[str]],
) -> dict[tuple[str, str], str]:
    """
    Find replacement article numbers for TRANSFERE targets using:
      1. Explicit CONCORDANCE / TRANSFERT links in LIENS if present.
      2. For Code du travail TRANSFERE articles: highest text-similarity match (>= 0.70)
         among articles starting within +/- 2 days of the transfer date.
      3. For other codes: live same-stem level twin (or unique new article) starting
         within +/- 2 days of the transfer date.
    """
    replacements: dict[tuple[str, str], str] = {}

    # Index CDT articles by start date
    cdt_by_start: dict[str, list[dict[str, Any]]] = defaultdict(list)
    cdt_transfere: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for a in cdt_articles:
        n = norm_num(a["num"])
        if not n:
            continue
        if a["etat"] not in EXCLUDED_ETATS and a["date_debut"]:
            cdt_by_start[a["date_debut"]].append(a)
        if a["etat"] == "TRANSFERE":
            cdt_transfere[n].append(a)

    cdt_live = live_by_code[CDT_CODE_ID]
    for n, vers in cdt_transfere.items():
        if n in cdt_live:
            continue
        vers.sort(key=lambda a: (a["date_fin"], a["id"]))
        last = vers[-1]
        # 1. Check explicit CONCORDANCE/TRANSFERT liens if available
        found = ""
        for lk in last.get("liens") or []:
            if lk.get("typelien") in ("CONCORDANCE", "TRANSFERT", "TRANSFERE") and lk.get("num"):
                cand_n = norm_num(lk["num"])
                if cand_n and cand_n != n and cand_n in cdt_live:
                    found = cand_n
                    break
        if found:
            replacements[(CDT_CODE_ID, n)] = found
            continue
        # 2. Match by text similarity on transfer date (+/- 2 days)
        tdate = last.get("date_fin", "")
        old_txt = " ".join((last.get("text") or "").split())
        if not tdate or not old_txt:
            continue
        best_num, best_sim = "", 0.0
        for dstr in _near_dates(tdate, 2):
            for c in cdt_by_start.get(dstr, []):
                cn = norm_num(c["num"])
                if not cn or cn == n:
                    continue
                ctxt = " ".join((c.get("text") or "").split())
                if not ctxt:
                    continue
                sim = SequenceMatcher(None, old_txt[:600], ctxt[:600]).ratio()
                # Prefer live target on near-tie
                bonus = 0.02 if cn in cdt_live else 0.0
                if sim + bonus > best_sim:
                    best_sim = sim + bonus
                    best_num = cn
        if best_num and best_sim >= 0.70:
            replacements[(CDT_CODE_ID, n)] = best_num

    # 3. Other codes TRANSFERE replacements (index has dates, no text)
    for cid, entry in codes_data["codes"].items():
        canon_cid = CODE_ID_CANONICAL.get(cid, cid)
        live_set = live_by_code.get(canon_cid, set())
        first_start: dict[str, str] = {}
        transfere_dates: dict[str, str] = {}
        for _aid, tup in entry["articles"].items():
            raw_num, etat, deb, fin = tup
            n = norm_num(raw_num)
            if not n:
                continue
            if deb and etat not in EXCLUDED_ETATS:
                if n not in first_start or deb < first_start[n]:
                    first_start[n] = deb
            if etat == "TRANSFERE" and fin:
                if n not in transfere_dates or fin > transfere_dates[n]:
                    transfere_dates[n] = fin
        by_first_start: dict[str, list[str]] = defaultdict(list)
        for n, d in first_start.items():
            if n in live_set:
                by_first_start[d].append(n)
        for n, tdate in transfere_dates.items():
            if n in live_set:
                continue
            pfx, stem = split_prefix_stem(n)
            # First check same-stem live twin starting near tdate
            twin_found = ""
            for alt_p in ("L", "R", "D", "A", ""):
                if alt_p != pfx and (alt_p + stem) in live_set:
                    if first_start.get(alt_p + stem) in _near_dates(tdate, 2):
                        twin_found = alt_p + stem
                        break
            if twin_found:
                replacements[(canon_cid, n)] = twin_found
            else:
                # If a single live article in that code has first_start == tdate, record it
                cands = sorted(set(by_first_start.get(tdate, [])))
                if len(cands) == 1:
                    replacements[(canon_cid, n)] = cands[0]

    return replacements

# Renamed/split codes whose articles live under an original or companion CID.
CODE_ID_CANONICAL = {
    "LEGITEXT000022197698": "LEGITEXT000006071367",  # Code rural et de la pêche maritime
    "LEGITEXT000031712069": "LEGITEXT000006074068",  # Code des pensions militaires d'invalidité et des victimes de guerre
    "LEGITEXT000037673300": "LEGITEXT000006071007",  # Code de la Légion d'honneur, de la Médaille militaire et de l'ordre national du Mérite
    "LEGITEXT000006071785": "LEGITEXT000023501962",  # Code minier (ancien + nouveau unified, both VIGUEUR in LEGI)
}

# Historical concordance tables excluded from normative prose citation checks (recorded separately in counts.json)
CONCORDANCE_TABLE_IDS = {
    "LEGIARTI000027298793",  # Annexe III: 2010 recodification concordance table ("Numérotation modifiée / Nouvelle numérotation")
}

# Friendly display titles for canonicalized CIDs
CANONICAL_TITLES = {
    "LEGITEXT000006072050": "Code du travail",
    "LEGITEXT000006071367": "Code rural et de la pêche maritime",
    "LEGITEXT000006074068": "Code des pensions militaires d'invalidité et des victimes de guerre",
    "LEGITEXT000006071007": "Code de la Légion d'honneur, de la Médaille militaire et de l'ordre national du Mérite",
    "LEGITEXT000023501962": "Code minier",
}

SUFFIX_WORDS = (
    "bis|ter|quater|quinquies|sexies|septies|octies|nonies|decies|"
    "undecies|duodecies|terdecies|quaterdecies|quindecies|sexdecies|"
    "septdecies|octodecies|novodecies|vicies|"
    "unvicies|duovicies|tervicies|quatervicies|quinvicies|sexvicies|"
    "septvicies|octovicies|novovicies|tricies"
)

# Article number regex: handles L./R./D./A./LO/R.*/D.*/L.* prefixes, numeric stems,
# space-in-place-of-hyphen typos like "L. 421 4" / "L. 422 10" before a code/conjunction,
# optional 1er/1°, multi-hyphen numeric subparts (never swallowing glued French words like "L. 1233-87procède"),
# Latin suffixes with word boundary (including CGI compound forms like "885 O bis", "44 sexies-0 A", "1649 quater-0 B bis").
ART_NUM_RE = re.compile(
    rf"(?P<pfx>(?:L\.?\s*O\.?|[LRDA])(?:\s*\.?\s*\*\s*|\s*\.\s*|\s+(?=\d))?)?"
    rf"(?P<num>\d{{3}}\s+\d{{1,2}}(?=\s+(?:du\s+code|de\s+ce|du\s+m[eê]me|ou\s+[LRD]|et\s+[LRD]|,))"
    rf"|\d+(?:er|°)?(?:-(?:\d+|[A-Z](?![a-zÀ-ÿ0-9])))*)"
    rf"(?P<suf>(?:\s+(?:{SUFFIX_WORDS})(?:-\d+)?\b|\s+[A-Z]{{1,2}}(?![a-zA-ZÀ-ÿ0-9]))*)",
    re.UNICODE,
)

# Introducer for article citations (either "article(s)/art." OR a list item "1° L. 6222-7" / "- L. ..." with no word "article")
ART_INTRO_RE = re.compile(
    r"(?:\b(?:[Aa]rticles?|[Aa]rt\.)\s+|(?:(?<=^)|(?<=[\n;]))\s*(?:\d+°(?:\s*(?:bis|ter|quater))?|[-–•])\s+(?=(?:L\.?\s*O\.?|[LRD])\.?\s*\*?\s*\d+-\d+))",
    re.UNICODE,
)

# Non-code statutory/regulatory instrument qualifiers
NON_CODE_QUAL_RE = re.compile(
    r"^\s*(?:"
    r"(?:de\s+la|d'une|de\s+cette(?:\s+m[eê]me)?|de\s+ladite|de\s+la\s+pr[eé]sente|de\s+la\s+m[eê]me)\s+(?P<k_loi>loi)\b|"
    r"(?:du|d'un|de\s+ce(?:\s+m[eê]me)?|dudit|du\s+pr[eé]sent|du\s+m[eê]me)\s+(?P<k_dec>d[eé]cret)\b|"
    r"(?:de\s+l'\s*|(?:d'une|de\s+cette(?:\s+m[eê]me)?|de\s+ladite|de\s+la\s+pr[eé]sente|de\s+la\s+m[eê]me)\s+)(?P<k_ord>ordonnance)\b|"
    r"(?:de\s+l'\s*|(?:du\s+pr[eé]sent|dudit|du\s+m[eê]me|de\s+cet)\s+)(?P<k_arr>arr[eê]t[eé])\b|"
    r"(?:du|d'un|de\s+ce|dudit|du\s+m[eê]me)\s+(?P<k_reg>r[eè]glement)\b|"
    r"(?:de\s+la|d'une|de\s+cette|de\s+ladite|de\s+la\s+m[eê]me)\s+(?P<k_dir>directive)\b|"
    r"(?:(?:de\s+la|du|des|d'un|d'une|de\s+cette|de\s+ce|dudit|de\s+ladite)\s+|de\s+l'\s*)"
    r"(?P<k_other>constitution|trait[eé]|convention|statut|charte|pacte|protocole|"
    r"d[eé]cision|d[eé]lib[eé]ration|d[eé]claration|accord|contrat|cahier\s+des\s+charges|"
    r"r[eè]glement\s+int[eé]rieur|annexe\s+(?:[IVX]+|\d+)\s+(?:de\s+la\s+directive|du\s+r[eè]glement|du\s+d[eé]cret))"
    r"\b)",
    re.IGNORECASE | re.UNICODE,
)

# Standalone mentions of laws, decrees, ordinances (for counts.json)
LAW_MENTION_RE = re.compile(
    r"\bloi\s+(?:organique\s+|constitutionnelle\s+)?(?:n°\s*\d{2,4}-\d+|du\s+\d{1,2}(?:er)?\s+[a-zéûîôà]+\s+\d{4})\b",
    re.IGNORECASE | re.UNICODE,
)
DECREE_MENTION_RE = re.compile(
    r"\bd[eé]cret(?:\s+en\s+Conseil\s+d'[EÉ]tat|\s+-loi)?\s+(?:n°\s*\d{2,4}-\d+|du\s+\d{1,2}(?:er)?\s+[a-zéûîôà]+\s+\d{4})\b",
    re.IGNORECASE | re.UNICODE,
)
ORDINANCE_MENTION_RE = re.compile(
    r"\bordonnance\s+(?:n°\s*\d{2,4}-\d+|du\s+\d{1,2}(?:er)?\s+[a-zéûîôà]+\s+\d{4})\b",
    re.IGNORECASE | re.UNICODE,
)

# Outdated names / institutions in live Code du travail text (O1)
OUTDATED_PATTERNS: list[dict[str, str]] = [
    {
        "id": "O1_ce",
        "label": "comité d'entreprise",
        "pattern": r"\bcomit[eé]s?\s+d['’]entreprise\b(?!\s+europ[eé]ens?\b)",
        "replacement": "comité social et économique (CSE)",
        "source": "Ordonnance n° 2017-1386 du 22 septembre 2017",
    },
    {
        "id": "O1_dp",
        "label": "délégué(s) du personnel",
        "pattern": r"\bd[eé]l[eé]gu[eé]s?\s+du\s+personnel\b",
        "replacement": "comité social et économique (CSE)",
        "source": "Ordonnance n° 2017-1386 du 22 septembre 2017",
    },
    {
        "id": "O1_chsct",
        "label": "comité d'hygiène, de sécurité et des conditions de travail / CHSCT",
        "pattern": r"\b(?:comit[eé]s?\s+d['’]hygi[eè]ne,\s*de\s+s[eé]curit[eé]\s+et\s+des\s+conditions\s+de\s+travail|CHSCT)\b",
        "replacement": "comité social et économique (CSE) / CSSCT",
        "source": "Ordonnance n° 2017-1386 du 22 septembre 2017",
    },
    {
        "id": "O1_dup",
        "label": "délégation unique du personnel",
        "pattern": r"\bd[eé]l[eé]gation\s+unique\s+du\s+personnel\b",
        "replacement": "comité social et économique (CSE)",
        "source": "Ordonnance n° 2017-1386 du 22 septembre 2017",
    },
    {
        "id": "O1_pole_emploi",
        "label": "Pôle emploi",
        "pattern": r"\bP[oô]le\s+emploi\b",
        "replacement": "France Travail (since 1 Jan 2024)",
        "source": "Loi n° 2023-1196 du 18 décembre 2023 pour le plein emploi, art. 6",
    },
    {
        "id": "O1_anpe",
        "label": "Agence nationale pour l'emploi / ANPE",
        "pattern": r"\b(?:Agence\s+nationale\s+pour\s+l['’]emploi|ANPE)\b",
        "replacement": "Pôle emploi (2008) puis France Travail (2024)",
        "source": "Loi n° 2008-126 du 13 février 2008 ; Loi n° 2023-1196 du 18 décembre 2023",
    },
    {
        "id": "O1_direccte",
        "label": "DIRECCTE / direction régionale des entreprises, de la concurrence, de la consommation, du travail et de l'emploi",
        "pattern": r"\b(?:DIRECCTE|direccte|directions?\s+r[eé]gionales?\s+des\s+entreprises,\s*de\s+la\s+concurrence,\s*de\s+la\s+consommation,\s*du\s+travail\s+et\s+de\s+l['’]emploi|directeurs?\s+r[eé]gionaux?\s+des\s+entreprises,\s*de\s+la\s+concurrence,\s*de\s+la\s+consommation,\s*du\s+travail\s+et\s+de\s+l['’]emploi)\b",
        "replacement": "DREETS (since 1 Apr 2021)",
        "source": "Décret n° 2020-1545 du 9 décembre 2020",
    },
    {
        "id": "O1_opca",
        "label": "organisme paritaire collecteur agréé / OPCA",
        "pattern": r"\b(?:organismes?\s+paritaires?\s+collecteurs?\s+agr[eé][eé]s?|OPCA)\b",
        "replacement": "opérateur de compétences (OPCO)",
        "source": "Loi n° 2018-771 du 5 septembre 2018",
    },
    {
        "id": "O1_cif",
        "label": "congé individuel de formation",
        "pattern": r"\bcong[eé]s?\s+individuels?\s+de\s+formation\b",
        "replacement": "projet de transition professionnelle (CPF de transition)",
        "source": "Loi n° 2018-771 du 5 septembre 2018",
    },
    {
        "id": "O1_dif",
        "label": "droit individuel à la formation",
        "pattern": r"\bdroit\s+individuel\s+[àa]\s+la\s+formation\b(?!\s+des\s+[eé]lus\s+locaux\b)",
        "replacement": "compte personnel de formation (CPF, since 1 Jan 2015)",
        "source": "Loi n° 2014-288 du 5 mars 2014",
    },
    {
        "id": "O1_fongecif",
        "label": "Fongecif",
        "pattern": r"\b(?:Fongecif|FONGECIF|fonds\s+de\s+gestion\s+du\s+cong[eé]\s+individuel\s+de\s+formation)\b",
        "replacement": "commissions paritaires interprofessionnelles régionales (Associations Transitions Pro)",
        "source": "Loi n° 2018-771 du 5 septembre 2018",
    },
    {
        "id": "O1_ti_tgi",
        "label": "tribunal d'instance / tribunal de grande instance",
        "pattern": r"\btribun(?:al|aux)\s+(?:de\s+grande\s+instance|d['’]instance)\b",
        "replacement": "tribunal judiciaire (since 1 Jan 2020)",
        "source": "Loi n° 2019-222 du 23 mars 2019 de programmation 2018-2022 et de réforme pour la justice, art. 95",
    },
    {
        "id": "O1_assedic",
        "label": "ASSEDIC",
        "pattern": r"\b(?:ASSEDIC|Assedic|associations?\s+pour\s+l['’]emploi\s+dans\s+l['’]industrie\s+et\s+le\s+commerce)\b",
        "replacement": "Pôle emploi (2008) puis France Travail (2024)",
        "source": "Loi n° 2008-126 du 13 février 2008",
    },
    {
        "id": "O1_ddtefp_drtefp",
        "label": "DDTEFP / DRTEFP",
        "pattern": r"\b(?:DDTEFP|DRTEFP|directions?\s+(?:d[eé]partementales?|r[eé]gionales?)\s+du\s+travail,\s*de\s+l['’]emploi\s+et\s+de\s+la\s+formation\s+professionnelle|directeurs?\s+(?:d[eé]partementaux?|r[eé]gionaux?)\s+du\s+travail,\s*de\s+l['’]emploi\s+et\s+de\s+la\s+formation\s+professionnelle)\b",
        "replacement": "DIRECCTE (2010) puis DREETS / DDETS (2021)",
        "source": "Décret n° 2009-1377 du 10 novembre 2009 ; Décret n° 2020-1545 du 9 décembre 2020",
    },
    {
        "id": "O1_cotorep",
        "label": "COTOREP",
        "pattern": r"\b(?:COTOREP|commissions?\s+techniques?\s+d['’]orientation\s+et\s+de\s+reclassement\s+professionnel)\b",
        "replacement": "commission des droits et de l'autonomie des personnes handicapées (CDAPH)",
        "source": "Loi n° 2005-102 du 11 février 2005",
    },
    {
        "id": "O1_tass",
        "label": "tribunal des affaires de sécurité sociale",
        "pattern": r"\btribun(?:al|aux)\s+des\s+affaires\s+de\s+s[eé]curit[eé]\s+sociale\b",
        "replacement": "pôle social du tribunal judiciaire (since 1 Jan 2019)",
        "source": "Loi n° 2016-1547 du 18 novembre 2016, art. 12",
    },
    {
        "id": "O1_cncp_cnefop_fpspp",
        "label": "CNCP / CNEFOP / FPSPP / COPANEF / COPAREF",
        "pattern": r"\b(?:Commission\s+nationale\s+de\s+la\s+certification\s+professionnelle|CNCP|Conseil\s+national\s+de\s+l['’]emploi,\s*de\s+la\s+formation\s+et\s+de\s+l['’]orientation\s+professionnelles|CNEFOP|Fonds\s+paritaire\s+de\s+s[eé]curisation\s+des\s+parcours\s+professionnels|FPSPP|COPANEF|COPAREF)\b",
        "replacement": "France compétences (since 1 Jan 2019)",
        "source": "Loi n° 2018-771 du 5 septembre 2018",
    },
    {
        "id": "O1_rsi",
        "label": "régime social des indépendants / RSI",
        "pattern": r"\b(?:r[eé]gime\s+social\s+des\s+ind[eé]pendants|caisse\s+nationale\s+du\s+r[eé]gime\s+social\s+des\s+ind[eé]pendants)\b",
        "replacement": "Sécurité sociale des indépendants / régime général (since 1 Jan 2018)",
        "source": "Loi n° 2017-1836 du 30 décembre 2017, art. 15",
    },
    {
        "id": "O1_cnamts",
        "label": "Caisse nationale d'assurance maladie des travailleurs salariés / CNAMTS",
        "pattern": r"\b(?:Caisse\s+nationale\s+d['’]assurance\s+maladie\s+des\s+travailleurs\s+salari[eé]s|CNAMTS)\b",
        "replacement": "Caisse nationale de l'assurance maladie (CNAM)",
        "source": "Loi n° 2017-1836 du 30 décembre 2017, art. 15",
    },
    {
        "id": "O1_periode_pro",
        "label": "période de professionnalisation",
        "pattern": r"\bp[eé]riodes?\s+de\s+professionnalisation\b",
        "replacement": "reconversion ou promotion par alternance (Pro-A)",
        "source": "Loi n° 2018-771 du 5 septembre 2018",
    },
]

# Decree-calling patterns in live L articles (D1)
# Match phrases where a live L article delegates an implementing rule to a decree
# (excluding references to a specific historical numbered/dated decree like "décret n° ..." or "décret du ...").
DECREE_CALL_RE = re.compile(
    r"(?:"
    r"(?:un|des|par|au|le|les|d'un)\s+d[eé]crets?(?:\s+en\s+Conseil\s+d['’][EÉ]tat|\s+pris\s+en\s+Conseil\s+d['’][EÉ]tat|\s+simple)?"
    r"(?!\s+(?:n°|du\s+\d|loi|\d{4}|(?:pris\s+)?en\s+application\s+de\s+l['’]article\b))"
    r"\s*(?:(?:d[eé]termine|fixe|pr[eé]cise|d[eé]finit|pr[eé]voit|adapte|compl[eè]te|organise|[eé]tablit|arr[eê]te|modifie)(?:nt)?|d[eé]terminent|fixent|pr[eé]cisent|d[eé]finissent|pr[eé]voient|adaptent|compl[eè]tent|organisent|[eé]tablissent|arr[eê]tent|modifient|fixant|d[eé]terminant|pr[eé]cisant|pr[eé]vus?|pris\s+pour)"
    r"|"
    r"(?:fix[eé]e?s?|d[eé]termin[eé]e?s?|pr[eé]cis[eé]e?s?|d[eé]finie?s?|pr[eé]vue?s?|adapt[eé]e?s?|[eé]tablie?s?|arr[eê]t[eé]e?s?|institu[eé]e?s?|autoris[eé]e?s?|accord[eé]e?s?|organis[eé]e?s?|r[eé]gie?s?|habilit[eé]e?s?|revaloris[eé]e?s?|major[eé]e?s?)\s+par\s+(?:un\s+|des\s+)?d[eé]crets?(?:\s+en\s+Conseil\s+d['’][EÉ]tat|\s+simple)?"
    r"(?!\s+(?:n°|du\s+\d|(?:pris\s+)?en\s+application\s+de\s+l['’]article\b))"
    r"|"
    r"(?:modalit[eé]s|conditions|r[eè]gles|crit[eè]res|seuils|taux|montants?|dur[eé]es?|d[eé]lais?|liste|contenu|composition|fonctionnement|proc[eé]dure|organisation)[^.;]{0,120}\b(?:par|d'un|un|des)\s+d[eé]crets?(?:\s+en\s+Conseil\s+d['’][EÉ]tat|\s+simple)?(?!\s+(?:n°|du\s+\d|(?:pris\s+)?en\s+application\s+de\s+l['’]article\b))"
    r")",
    re.IGNORECASE | re.UNICODE,
)


def strip_accents(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn"
    )


def norm_text_key(s: str) -> str:
    s = strip_accents(s).lower()
    s = s.replace("’", "'").replace("œ", "oe").replace("æ", "ae")
    s = re.sub(r"[^a-z0-9']+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_num(raw: str) -> str:
    """Normalize a French statutory article number to a canonical ASCII/UTF-8 key string."""
    s = strip_accents(str(raw).strip())
    s = s.replace("’", "'")
    s = re.sub(r"\s+", " ", s).strip()
    # Normalize LO / L.O. / L* / R* / D* / A* prefixes
    m_lo = re.match(r"^L\s*\.?\s*O\s*\.?\s*\*?\s*(\d.*)$", s, re.IGNORECASE)
    if m_lo:
        s = "LO" + m_lo.group(1)
    else:
        m_p = re.match(r"^([LRDA])\s*\.?\s*\*?\s*(\d.*)$", s, re.IGNORECASE)
        if m_p:
            s = m_p.group(1).upper() + m_p.group(2)
    # Normalize 1er / 1° -> 1 (only when immediately after prefix or start)
    s = re.sub(r"^(LO|[LRDA])?(\d+)(?:er|°)\b", lambda m: (m.group(1) or "") + m.group(2), s)
    # Remove spaces around hyphens
    s = re.sub(r"\s*-\s*", "-", s)
    # Normalize CGI hyphen-before-trailing-letter suffix: "150-0-A" -> "150-0 A" (0 collisions across all 111 codes)
    s = re.sub(r"^((?:LO|[LRDA])?\d+(?:-\d+)+)-([A-Z])$", r"\1 \2", s)
    # Lowercase Latin suffix words, uppercase single/double letter suffixes (only for article numbers, not "Annexe ...")
    if not s.lower().startswith("annexe"):
        tokens = s.split(" ")
        out_toks = [tokens[0]]
        for tok in tokens[1:]:
            if re.fullmatch(rf"(?:{SUFFIX_WORDS})(?:-\d+)?", tok, re.IGNORECASE):
                out_toks.append(tok.lower())
            elif re.fullmatch(r"[A-Za-z]{1,2}", tok):
                out_toks.append(tok.upper())
            else:
                out_toks.append(tok)
        s = " ".join(out_toks).strip()
    return s


def compact_num(normed: str) -> str:
    """Compact form ignoring hyphens, spaces, and dots (for R1_typography lookup)."""
    return re.sub(r"[\s.\-]", "", normed).upper()


def hamming_dist(a: str, b: str) -> int:
    if len(a) != len(b):
        return 99
    return sum(1 for x, y in zip(a, b) if x != y)


def is_one_digit_source_chapter_typo(src_num: str, target_num: str, cdt_live: set[str]) -> str:
    """
    Detect a 1-digit chapter-prefix typo against the source article's own chapter
    (e.g. R2421-8 -> L2431-3 where L2421-3 is live; R5522-14 -> R5222-12 where R5522-12 is live).
    Returns the live target in source chapter if matched, else "".
    """
    src_ch = chapter_prefix_of(src_num)
    tpfx, tstem = split_prefix_stem(target_num)
    tch = chapter_prefix_of(target_num)
    if not src_ch or not tch or tpfx not in ("L", "R", "D") or src_ch == tch:
        return ""
    if hamming_dist(src_ch, tch) == 1:
        rest = tstem[len(tch) :]  # includes leading '-'
        cand = tpfx + src_ch + rest
        if cand in cdt_live:
            return cand
    return ""


def parse_lien_label_num(label: str) -> str:
    """Extract the article number from a DILA LEGI LIEN label like 'Code du travail - art. D6332-18 (V)'."""
    if not label:
        return ""
    m = re.search(r"-\s*art\.\s*(.+?)(?:\s*\([A-Za-z]+\))?\s*$", label.strip())
    if not m:
        return ""
    return m.group(1).strip()


def find_target_in_text(text: str, target_num: str) -> tuple[int, int] | None:
    """Search for normalized `target_num` in article prose text before labelling a row 'LIENS only'."""
    if not target_num or target_num.lower().startswith("annexe"):
        return None
    pfx, stem = split_prefix_stem(target_num)
    if pfx == "LO":
        pat = r"L\.?\s*O\.?\s*\*?\s*" + re.escape(stem)
    elif pfx:
        pat = re.escape(pfx) + r"\s*\.?\s*\*?\s*" + re.escape(stem)
    else:
        pat = re.escape(stem)
    # Allow flexible whitespace where target_num has spaces
    pat = pat.replace(r"\ ", r"\s+")
    m = re.search(rf"(?<![0-9A-Za-z\-]){pat}(?![0-9A-Za-z\-])", text)
    if not m:
        return None
    return (m.start(), m.end())


def split_prefix_stem(normed: str) -> tuple[str, str]:
    """Split normalized article number into (prefix, stem). Prefix in {'LO','L','R','D','A',''}."""
    if normed.startswith("LO") and len(normed) > 2 and normed[2].isdigit():
        return "LO", normed[2:]
    if len(normed) > 1 and normed[0] in ("L", "R", "D", "A") and normed[1].isdigit():
        return normed[0], normed[1:]
    return "", normed


def chapter_prefix_of(normed: str) -> str | None:
    """For Code du travail numbered articles like L1234-9 or R1234-9-1, return '1234'."""
    pfx, stem = split_prefix_stem(normed)
    if pfx not in ("L", "R", "D"):
        return None
    m = re.match(r"^(\d+)-", stem)
    if not m:
        return None
    return m.group(1)


def make_excerpt(text: str, start: int, end: int, radius: int = 95) -> str:
    lo = max(0, start - radius)
    hi = min(len(text), end + radius)
    snippet = re.sub(r"\s+", " ", text[lo:hi]).strip()
    if lo > 0:
        snippet = "..." + snippet
    if hi < len(text):
        snippet = snippet + "..."
    return snippet


def build_code_matcher(codes_data: dict[str, Any]) -> tuple[list[tuple[str, str, re.Pattern[str]]], dict[str, str]]:
    """
    Build longest-first regex matcher for all French code names -> canonical code_id,
    plus code_id -> display title map.
    """
    id_to_title: dict[str, str] = dict(CANONICAL_TITLES)
    name_to_id: dict[str, str] = {}

    # Priority: code_en_vigueur first, then code_non_vigueur
    items = list(codes_data["codes"].items())
    items.sort(key=lambda kv: (0 if kv[1]["meta"].get("bucket") == "code_en_vigueur" else 1, kv[0]))

    for cid, entry in items:
        canon_cid = CODE_ID_CANONICAL.get(cid, cid)
        title = entry["meta"].get("title", "").strip().rstrip(".")
        if canon_cid not in id_to_title and title:
            id_to_title[canon_cid] = title
        if not title:
            continue
        k = norm_text_key(title)
        if k and k not in name_to_id:
            name_to_id[k] = canon_cid
        # Also register title without parenthetical "(nouveau)" or ", CGI"
        k_noparen = re.sub(r"\s*\([^)]*\)", "", title).split(",")[0].strip()
        k2 = norm_text_key(k_noparen)
        if k2 and k2 not in name_to_id:
            name_to_id[k2] = canon_cid

    # Explicit aliases & disambiguations
    aliases = {
        "code du travail": CDT_CODE_ID,
        "present code": CDT_CODE_ID,
        "code rural": "LEGITEXT000006071367",
        "code rural et de la peche maritime": "LEGITEXT000006071367",
        "code rural ancien": "LEGITEXT000006071366",
        "code general des impots": "LEGITEXT000006069577",
        "cgi": "LEGITEXT000006069577",
        "annexe i au code general des impots": "LEGITEXT000006069568",
        "annexe ii au code general des impots": "LEGITEXT000006069569",
        "annexe iii au code general des impots": "LEGITEXT000006069574",
        "annexe iv au code general des impots": "LEGITEXT000006069576",
        "livre des procedures fiscales": "LEGITEXT000006069583",
        "code de la securite sociale": "LEGITEXT000006073189",
        "code de securite sociale": "LEGITEXT000006073189",  # Official text variant in R3334-4
        "code la securite sociale": "LEGITEXT000006073189",  # Official text typo in L3312-3
        "code de la securite socialeet": "LEGITEXT000006073189",  # Official text typo in R6333-6-3
        "code de commerce": "LEGITEXT000005634379",
        "code du commerce": "LEGITEXT000005634379",  # Official text variant in D3332-8-2, L2312-17
        "code penal": "LEGITEXT000006070719",
        "code civil": "LEGITEXT000006070721",
        "code de procedure civile": "LEGITEXT000006070716",
        "nouveau code de procedure civile": "LEGITEXT000006070716",
        "code de procedure penale": "LEGITEXT000006071154",
        "code de la sante publique": "LEGITEXT000006072665",
        "code de l'action sociale et des familles": "LEGITEXT000006074069",
        "code de l'education": "LEGITEXT000006071191",
        "code monetaire et financier": "LEGITEXT000006072026",
        "code de la construction et de l'habitation": "LEGITEXT000006074096",
        "code de l'entree et du sejour des etrangers et du droit d'asile": "LEGITEXT000006070158",
        "code general des collectivites territoriales": "LEGITEXT000006070633",
        "code des relations entre le public et l'administration": "LEGITEXT000031366350",
        "code des relations du public avec l'administration": "LEGITEXT000031366350",  # Official variant in D3332-21-3-1
        "code de l'environnement": "LEGITEXT000006074220",
        "code de la l'environnement": "LEGITEXT000006074220",  # Official text typo in D4153-33
        "code de la consommation": "LEGITEXT000006069565",
        "code de la defense": "LEGITEXT000006071307",
        "code de la securite interieure": "LEGITEXT000025503132",
        "code de justice administrative": "LEGITEXT000006070933",
        "code de l'organisation judiciaire": "LEGITEXT000006071164",
        "code des transports": "LEGITEXT000023086525",
        "code de la route": "LEGITEXT000006074228",
        "code de la mutualite": "LEGITEXT000006074067",
        "code general de la fonction publique": "LEGITEXT000044416551",
        "code des pensions militaires d'invalidite et des victimes de la guerre": "LEGITEXT000006074068",
        "code des pensions militaires d'invalidite et des victimes de guerre": "LEGITEXT000006074068",
        "code penitentiaire": "LEGITEXT000045476241",
        "code de la propriete intellectuelle": "LEGITEXT000006069414",
        "code du sport": "LEGITEXT000006071318",
        "code du service national": "LEGITEXT000006071335",
        "code des pensions de retraite des marins francais du commerce de peche ou de plaisance": "LEGITEXT000006074066",
        "code des pensions civiles et militaires de retraite": "LEGITEXT000006070302",
        "code des pensions civiles et militaires de retraites": "LEGITEXT000006070302",  # Official plural variant in D3142-8
        "code minier": "LEGITEXT000023501962",
        "code minier nouveau": "LEGITEXT000023501962",
        "code forestier": "LEGITEXT000025244092",
        "code forestier nouveau": "LEGITEXT000025244092",
        "code du tourisme": "LEGITEXT000006074073",
        "code des assurances": "LEGITEXT000006073984",
        "code de l'urbanisme": "LEGITEXT000006074075",
        "code des douanes": "LEGITEXT000006071570",
        "code electoral": "LEGITEXT000006070239",
        "code des ports maritimes": "LEGITEXT000006074233",
        "code de l'aviation civile": "LEGITEXT000006074234",
        "code des postes et des communications electroniques": "LEGITEXT000006070987",
        "code de la commande publique": "LEGITEXT000037701019",
        "code des marches publics": "LEGITEXT000005627819",
        "code du patrimoine": "LEGITEXT000006074236",
        "code de l'energie": "LEGITEXT000023983208",
        "code de l'artisanat": "LEGITEXT000006075116",
        "code de la recherche": "LEGITEXT000006071190",
        "code du cinema et de l'image animee": "LEGITEXT000020908868",
        "code general de la propriete des personnes publiques": "LEGITEXT000006070299",
        "code des juridictions financieres": "LEGITEXT000006070249",
        "code des procedures civiles d'execution": "LEGITEXT000025024948",
        "code de la voirie routiere": "LEGITEXT000006070667",
        "code de justice militaire": "LEGITEXT000006071360",
        "code des impositions sur les biens et services": "LEGITEXT000044595989",
        "code de la justice penale des mineurs": "LEGITEXT000039086952",
        "code du travail maritime": "LEGITEXT000006072051",
        "code du travail applicable a mayotte": "LEGITEXT000006072052",
        "code des communes": "LEGITEXT000006070162",
        "code des communes de la nouvelle caledonie": "LEGITEXT000006070300",
        "code de la famille et de l'aide sociale": "LEGITEXT000006072637",
        "code de l'expropriation pour cause d'utilite publique": "LEGITEXT000006074224",
        "code disciplinaire et penal de la marine marchande": "LEGITEXT000006071188",
        "code de la legion d'honneur et de la medaille militaire": "LEGITEXT000006071007",
        "code de la legion d'honneur de la medaille militaire et de l'ordre national du merite": "LEGITEXT000006071007",
        "code du domaine de l'etat": "LEGITEXT000006070208",
        "code du domaine public fluvial et de la navigation interieure": "LEGITEXT000006074237",
        "code de l'enseignement technique": "LEGITEXT000006071014",
        "code de la nationalite francaise": "LEGITEXT000006071189",
        "code des debits de boissons et des mesures contre l'alcoolisme": "LEGITEXT000006075115",
    }
    name_to_id.update(aliases)

    # Sort longest key first so "code du travail maritime" matches before "code du travail"
    patterns: list[tuple[str, str, re.Pattern[str]]] = []
    for k, cid in sorted(name_to_id.items(), key=lambda kv: (-len(kv[0]), kv[0])):
        # Allow flexible punctuation/hyphens/spaces between words
        words = k.split(" ")
        regex_str = r"[\s,\-–'’]+".join(re.escape(w).replace(r"\'", r"['’]") for w in words)
        pat = re.compile(rf"^\s*(?:du|au|de\s+l'\s*|de\s+la|des|le|la|l'\s*|en\s+application\s+du)?\s*{regex_str}\b", re.IGNORECASE)
        patterns.append((k, cid, pat))

    return patterns, id_to_title


# Coordination tokens allowed between an article list and a trailing code/instrument qualifier
COORD_PREFIX_RE = re.compile(
    r"^(?:\s*(?:"
    r",|;|et\b|ou\b|ainsi\s+que\b|respectivement\b|suivants?\b|à\b|a\b|"
    r"a\s+l'exception\b|exception\b|"
    r"partie\b|legislative\b|reglementaire\b|"
    r"premier\b|premiere\b|deuxieme\b|second\b|seconde\b|troisieme\b|quatrieme\b|cinquieme\b|sixieme\b|"
    r"septieme\b|huitieme\b|neuvieme\b|dixieme\b|dernier\b|derniere\b|avant-dernier\b|avant-derniere\b|"
    r"phrases?\b|alineas?\b|al\.|§|paragraphes?\b|chapitres?\b|titres?\b|livres?\b|"
    r"sections?\b|sous-sections?\b|articles?\b|art\.|annexes?\b|"
    r"du\b|de\b|des\b|la\b|le\b|l'|les\b|au\b|aux\b|par\b|dans\b|sa\b|leur\b|redaction\b|applicable\b|"
    r"ci-dessus\b|ci-dessous\b|precites?\b|susvises?\b|mentionnes?\b|vises?\b|prevus?\b|"
    r"(?:LO|[LRDA])\.?\s*\*?\s*\d+(?:er|e|eme|°)?(?:-\d+)*(?:\s+(?:bis|ter|quater|quinquies|sexies|[a-z]{1,2}))*\b|"
    r"\d+(?:er|e|eme|°)?(?:\s+(?:bis|ter|quater|quinquies|sexies|[a-z]{1,2}))*\b|"
    r"(?:Ier|IV|VI{0,3}|I{1,3}|X[IV]{0,3})\b|"
    r"\(?\d+°?\)?|\([IVX]+\)|[a-z]\)"
    r"))+\s*$",
    re.IGNORECASE,
)

# Leading subdivision noise immediately after an article number before its code qualifier
SUBDIV_SKIP_RE = re.compile(
    r"^(?:\s*(?:,|et|ou)?\s*(?:"
    r"suivants?|"
    r"(?:premier|deuxieme|second|troisieme|quatrieme|cinquieme|sixieme|dernier|avant-dernier|\d+(?:er|e|eme)?)\s+alineas?|"
    r"alineas?\s+\d+(?:\s*(?:et|ou|a)\s*\d+)?|"
    r"al\.\s*\d+|"
    r"ci-dessus|ci-dessous|precites?|susvises?|"
    r"(?:Ier|IV|VI{0,3}|I{1,3}|X[IV]{0,3})(?:\s*,\s*(?:Ier|IV|VI{0,3}|I{1,3}|X[IV]{0,3}))*|"
    r"\d+°|"
    r"\([a-z0-9°IVX]+\)|"
    r"[a-z]\)"
    r"))+",
    re.IGNORECASE,
)

ANAPHORA_CODE_RE = re.compile(
    r"^\s*(?:(?P<meme>(?:du|de\s+ce)\s+meme\s+(?:code|livre))|(?P<dudit>dudit\s+(?:code|livre))|(?P<ce>de\s+ce\s+(?:code|livre)))\b",
    re.IGNORECASE,
)

EXPLICIT_CDT_RE = re.compile(
    r"^\s*(?:du\s+present\s+code|du\s+code\s+du\s+travail(?!\s+(?:maritime|applicable)))\b",
    re.IGNORECASE,
)

# Any explicit code mention in text (for tracking last_named_code across the article)
ANY_CODE_MENTION_RE = re.compile(
    r"\b(?:du\s+present\s+code|(?:du|au|le|de\s+l'\s*)?(?:nouveau\s+|ancien\s+)?(?:annexe\s+[ivx]+\s+au\s+code\s+general\s+des\s+impots|code(?:\s+[a-z']+){1,11}|livre\s+des\s+procedures\s+fiscales))\b",
    re.IGNORECASE,
)

# Search for trailing qualifier in coordinated list
QUAL_TRIGGER_RE = re.compile(
    r"(?:^|(?<=[\s,]))(?:"
    r"du\s+present\s+code\b|"
    r"(?:du|de\s+ce)\s+meme\s+(?:code|livre)\b|"
    r"dudit\s+(?:code|livre)\b|"
    r"de\s+ce\s+(?:code|livre)\b|"
    r"de\s+l'\s*annexe\s+[ivx]+\s+au\s+code\s+general\s+des\s+impots\b|"
    r"(?:(?:du|au)\s+)?(?:nouveau\s+|ancien\s+)?code\s+(?:de|du|des|d'|la|civil|penal|rural|minier|forestier|electoral|monetaire|general|disciplinaire|penitentiaire)\b|"
    r"(?:du|au)\s+livre\s+des\s+procedures\s+fiscales\b|"
    r"(?:de\s+la|de\s+cette(?:\s+meme)?|de\s+ladite|de\s+la\s+presente|de\s+la\s+meme)\s+loi\b|"
    r"(?:du|de\s+ce(?:\s+meme)?|dudit|du\s+present|du\s+meme)\s+decret\b|"
    r"(?:de\s+l'\s*|(?:de\s+cette(?:\s+meme)?|de\s+ladite|de\s+la\s+presente|de\s+la\s+meme)\s+)ordonnance\b|"
    r"(?:de\s+l'\s*|(?:du\s+present|dudit|du\s+meme)\s+)arrete\b|"
    r"(?:du|de\s+ce|dudit|du\s+meme)\s+reglement\b|"
    r"(?:de\s+la|de\s+cette|de\s+ladite|de\s+la\s+meme)\s+directive\b|"
    r"(?:(?:de\s+la|du)\s+|de\s+l'\s*)(?:constitution|traite|convention|statut|charte|pacte|protocole|decision|deliberation|declaration|accord)\b"
    r")",
    re.IGNORECASE,
)


def match_code_qualifier(tail_norm: str, code_patterns: list[tuple[str, str, re.Pattern[str]]]) -> tuple[str, str] | None:
    """
    If `tail_norm` (accent-stripped, lowercase) starts with a code or instrument qualifier,
    return (kind, value):
      ('code', code_id)
      ('anaphora', 'meme'|'dudit'|'ce')
      ('non_code', 'loi'|'decret'|'ordonnance'|'arrete'|'reglement'|'directive'|'other')
    """
    if EXPLICIT_CDT_RE.match(tail_norm):
        return ("code", CDT_CODE_ID)
    m_ana = ANAPHORA_CODE_RE.match(tail_norm)
    if m_ana:
        if m_ana.group("meme"):
            return ("anaphora", "meme")
        if m_ana.group("dudit"):
            return ("anaphora", "dudit")
        return ("anaphora", "ce")
    # Check "de l'annexe I/II/III/IV au code général des impôts" BEFORE generic non-code check
    m_ann = re.match(r"^\s*de\s+l'\s*annexe\s+(iv|iii|ii|i)\s+au\s+code\s+general\s+des\s+impots\b", tail_norm)
    if m_ann:
        ann_map = {
            "i": "LEGITEXT000006069568",
            "ii": "LEGITEXT000006069569",
            "iii": "LEGITEXT000006069574",
            "iv": "LEGITEXT000006069576",
        }
        return ("code", ann_map[m_ann.group(1).lower()])
    m_nc = NON_CODE_QUAL_RE.match(tail_norm)
    if m_nc:
        for grp, label in [
            ("k_loi", "loi"),
            ("k_dec", "decret"),
            ("k_ord", "ordonnance"),
            ("k_arr", "arrete"),
            ("k_reg", "reglement"),
            ("k_dir", "directive"),
            ("k_other", "other"),
        ]:
            if m_nc.group(grp):
                return ("non_code", label)
    # Check named codes (also allow omitted "du" like "code de la sécurité sociale" in D3345-5/D5212-5)
    if re.match(r"^\s*(?:(?:du|au|de\s+l'\s*|des)\s+)?(?:nouveau\s+|ancien\s+)?(?:code\s+(?:de|du|des|d'|la|civil|penal|rural|minier|forestier|electoral|monetaire|general|disciplinaire|penitentiaire)|livre\s+des\s+procedures|cgi\b|annexe\s+[ivx]+\s+au\s+code)", tail_norm):
        for _, cid, pat in code_patterns:
            if pat.match(tail_norm):
                return ("code", cid)
    return None


def find_code_mentions_in_text(text_norm: str, code_patterns: list[tuple[str, str, re.Pattern[str]]]) -> list[tuple[int, str]]:
    """Return sorted list of (pos, code_id) for every explicit code name appearing in the article."""
    mentions: list[tuple[int, str]] = []
    for m in ANY_CODE_MENTION_RE.finditer(text_norm):
        seg = m.group(0)
        if EXPLICIT_CDT_RE.match(seg):
            mentions.append((m.start(), CDT_CODE_ID))
            continue
        for _, cid, pat in code_patterns:
            if pat.match(seg):
                mentions.append((m.start(), cid))
                break
    return mentions


def find_quoted_amendment_spans(text: str) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """
    Find character spans of quoted text inside overseas/textual amendment clauses:
      - all_quoted: 'les mots : "..."' (unqualified / 'du même code' citations inherit host article's code)
      - deleted_quoted: 'les mots : "..." sont supprimés' (words being deleted from a host article, not an operative citation)
    """
    all_spans: list[tuple[int, int]] = []
    del_spans: list[tuple[int, int]] = []
    for m in re.finditer(
        r'\bles\s+mots\s*:\s*(?:"[^"]{1,500}"|“[^”]{1,500}”|«[^»]{1,500}»)(?P<after>\s*sont\s+supprim[eé]s\b)?',
        text,
        re.IGNORECASE | re.UNICODE,
    ):
        span = (m.start(), m.end())
        all_spans.append(span)
        if m.group("after"):
            del_spans.append(span)
    return all_spans, del_spans


def is_in_decree_or_law_title(text_norm: str, pos: int) -> bool:
    """
    Detect citations embedded inside the title of a historical decree/law/ordinance,
    e.g. 'du décret n° 98-1024 du 12 novembre 1998 portant application de l'article R. 322-7'.
    """
    win = text_norm[max(0, pos - 140) : pos]
    return bool(
        re.search(
            r"\b(?:decret|loi|ordonnance|arrete)\s+(?:n°\s*[\d\-]+|du\s+\d{1,2}(?:er)?\s+[a-z]+\s+\d{4})"
            r"(?:\s+du\s+\d{1,2}(?:er)?\s+[a-z]+\s+\d{4})?\s+"
            r"(?:portant\s+application|pris\s+pour\s+l'application|relatif\s+a\s+l'application|modifiant)\b[^.;]{0,45}$",
            win,
        )
    )


def extract_article_references(
    text: str,
    code_patterns: list[tuple[str, str, re.Pattern[str]]],
    cdt_live_set: set[str],
    live_by_code: dict[str, set[str]],
    inactive_by_code: dict[str, dict[str, tuple[str, str]]],
) -> tuple[list[dict[str, Any]], Counter[str]]:
    """
    Extract all article citations from prose text of a live Code du travail article.
    Returns (code_refs, non_code_ref_counts).
    """
    text_norm = strip_accents(text).lower().replace("’", "'")
    code_mentions = find_code_mentions_in_text(text_norm, code_patterns)
    quoted_amend_spans, deleted_amend_spans = find_quoted_amendment_spans(text)

    def in_quoted_amendment(pos: int) -> bool:
        return any(lo <= pos < hi for lo, hi in quoted_amend_spans)

    def in_deleted_amendment(pos: int) -> bool:
        return any(lo <= pos < hi for lo, hi in deleted_amend_spans)

    def last_code_before(pos: int, prefer_external: bool = False) -> str | None:
        cand = None
        for mpos, cid in code_mentions:
            if mpos < pos:
                if not prefer_external or cid != CDT_CODE_ID:
                    cand = cid
            else:
                break
        return cand

    non_code_mentions: list[tuple[int, str]] = []
    for pat_nc, kind_nc in [
        (r"\bloi\s+(?:organique\s+|constitutionnelle\s+)?(?:n°\s*\d|du\s+\d)", "loi"),
        (r"\bd[eé]cret(?:\s+en\s+Conseil\s+d'[EÉ]tat|\s+-loi)?\s+(?:n°\s*\d|du\s+\d)", "decret"),
        (r"\bordonnance\s+(?:n°\s*\d|du\s+\d)", "ordonnance"),
        (r"\barr[eê]t[eé]\s+(?:n°\s*\d|du\s+\d)", "arrete"),
        (r"\br[eè]glement\s+(?:\(?(?:UE|CE|CEE|Euratom)\)?|n°\s*\d)", "reglement"),
        (r"\bdirective\s+(?:\(?(?:UE|CE|CEE)\)?|\d{2,4}/)", "directive"),
        (r"\bconvention\s+(?:internationale|europ[eé]enne|collective|du\s+\d|n°\s*\d)", "other"),
        (r"\bconstitution\b", "other"),
    ]:
        for mm in re.finditer(pat_nc, text, re.IGNORECASE | re.UNICODE):
            non_code_mentions.append((mm.start(), kind_nc))
    non_code_mentions.sort()

    def last_non_code_before(pos: int, window: int = 300) -> str | None:
        cand = None
        for mpos, k in non_code_mentions:
            if mpos < pos and pos - mpos <= window:
                cand = k
            elif mpos >= pos:
                break
        return cand

    refs: list[dict[str, Any]] = []
    non_code_counts: Counter[str] = Counter()
    seen_article_code: dict[str, str] = {}
    seen_range_codes: list[tuple[str, int, int, str]] = []  # (pfx_chap_prefix, lo_num, hi_num, ext_cid)
    seen_chapter_in_sentence: list[tuple[int, str, str]] = []  # (pos, pfx_chap, ext_cid)
    consumed_until = -1
    n = len(text)

    def lookup_seen_range_code(normed: str) -> str | None:
        m_n = re.match(r"^((?:LO|[LRDA])\d+-)(\d+)$", normed)
        if not m_n:
            return None
        p_ch, num_i = m_n.group(1), int(m_n.group(2))
        for r_pch, r_lo, r_hi, r_cid in reversed(seen_range_codes):
            if r_pch == p_ch and r_lo <= num_i <= r_hi:
                return r_cid
        return None

    def lookup_same_sentence_chapter_code(pos: int, normed: str) -> str | None:
        """
        If an external article of the SAME chapter (e.g. L. 426-12 du même code) was bound
        earlier in the same sentence/item (no '.' or ';' between), inherit its external code
        (fixes R5221-2 5°: 'L. 426-12 du même code ... ou en application de l'article L. 426-13').
        """
        m_n = re.match(r"^((?:LO|[LRDA])\d+-)", normed)
        if not m_n:
            return None
        p_ch = m_n.group(1)
        for s_pos, s_pch, s_cid in reversed(seen_chapter_in_sentence):
            if s_pos < pos and s_pch == p_ch and s_cid != CDT_CODE_ID:
                between = text[s_pos:pos]
                if len(between) <= 220 and "." not in between and ";" not in between and "\n" not in between:
                    return s_cid
        return None

    for m in ART_INTRO_RE.finditer(text):
        if m.start() < consumed_until:
            continue
        if in_deleted_amendment(m.start()):
            non_code_counts["quoted_amendment_fragment"] += 1
            continue
        if is_in_decree_or_law_title(text_norm, m.start()):
            non_code_counts["in_instrument_title"] += 1
            continue

        lookbehind_raw = text_norm[max(0, m.start() - 35) : m.start()]
        is_son_article = bool(re.search(r"\b(?:son|ses|leur|leurs)\s+$", lookbehind_raw))
        is_same_article_anaphora = bool(re.search(r"\b(?:memes?|dudit|audit|ledit|desdits|auxdits|lesdits)\s+$", lookbehind_raw))

        # Outer loop handles chains like "les articles X du code A, Y du code B et Z du code C"
        group_cursor = m.end()
        first_group = True

        while group_cursor < n:
            cursor = group_cursor
            items: list[dict[str, Any]] = []
            last_pfx = ""
            prev_was_range_to = False

            while cursor < n:
                while cursor < n and text[cursor].isspace():
                    cursor += 1
                num_m = ART_NUM_RE.match(text, cursor)
                if not num_m:
                    break
                raw_num = num_m.group(0).strip()
                has_pfx = bool(num_m.group("pfx"))
                normed = norm_num(raw_num)
                pfx, stem = split_prefix_stem(normed)
                if not has_pfx and prev_was_range_to and items:
                    prev_norm = items[-1]["norm"]
                    m_ch = re.match(r"^((?:LO|[LRDA])\d+-)\d+", prev_norm)
                    if m_ch and re.fullmatch(r"\d+", stem):
                        # Pure bare number range end like "L. 2241-1 à 2" or "L. 2241-7 à 17"
                        normed = m_ch.group(1) + stem
                        pfx, stem = split_prefix_stem(normed)
                    elif last_pfx and re.match(r"^\d+-\d+", stem):
                        # Chapter-included range end without prefix like "D. 6222-26 à 6222-32"
                        normed = last_pfx + stem
                        pfx = last_pfx
                elif not has_pfx and last_pfx and re.match(r"^\d+-\d+", stem):
                    normed = last_pfx + stem
                    pfx = last_pfx
                elif pfx:
                    last_pfx = pfx

                items.append(
                    {
                        "raw": raw_num,
                        "norm": normed,
                        "pfx": pfx,
                        "start": num_m.start(),
                        "end": num_m.end(),
                        "is_range_start": False,
                        "is_range_end": False,
                        "range_text": "",
                    }
                )
                prev_was_range_to = False
                cursor = num_m.end()

                # Allow inline subdivision notes inside a list (e.g. "L. 631-19 (II), L. 641-4, dernier alinéa, et L. 642-5",
                # "L. 1233-35 premier alinéa et, le cas échéant, L. 2325-35")
                sub_inline = re.match(
                    r"\s*(?:\([IVX0-9°a-z]+\)|(?:,\s*)?(?:premier|deuxi[eè]me|second|troisi[eè]me|quatri[eè]me|cinqui[eè]me|dernier|avant-dernier)\s+alin[eé]as?)",
                    text[cursor:],
                    re.IGNORECASE | re.UNICODE,
                )
                if sub_inline:
                    cursor += sub_inline.end()

                # Check connector: ",", ", et", ", ou", "et", "ou", "et, le cas échéant,", "à"
                conn_m = re.match(
                    r"\s*(?P<conn>,\s*(?:et|ou)\b(?:\s*,\s*le\s+cas\s+[eé]ch[eé]ant\s*,)?|"
                    r"(?:\bet\b|\bou\b)\s*,\s*le\s+cas\s+[eé]ch[eé]ant\s*,|"
                    r",|\bet\b|\bou\b|\bà\b(?!\s+suivants?\b))\s*",
                    text[cursor:],
                    re.IGNORECASE | re.UNICODE,
                )
                if not conn_m:
                    break
                conn_word = conn_m.group("conn").strip().lower()
                next_pos = cursor + conn_m.end()

                if re.match(
                    r"(?:alin[eé]as?|al\.|§|paragraphes?|suivants?|ci-dessus|ci-dessous|"
                    r"du\b|de\b|des\b|la\b|le\b|l'|les\b|au\b|aux\b|"
                    r"euros?|francs?|ans?|mois|jours?|heures?|semaines?|pour\s+cent|%)\b",
                    text[next_pos:],
                    re.IGNORECASE | re.UNICODE,
                ):
                    break
                if re.match(r"\d+(?:°|er\s+alin|e\s+alin|[eè]me\s+alin)", text[next_pos:], re.IGNORECASE):
                    break

                next_num_m = ART_NUM_RE.match(text, next_pos)
                if not next_num_m:
                    break

                if conn_word == "à":
                    items[-1]["is_range_start"] = True
                    items[-1]["_pending_range"] = True
                    prev_was_range_to = True
                    cursor = next_pos
                else:
                    cursor = next_pos

            if not items:
                break

            consumed_until = max(consumed_until, cursor)

            # Finalize range markers
            for idx in range(len(items) - 1):
                if items[idx].pop("_pending_range", False):
                    items[idx + 1]["is_range_end"] = True
                    rtxt = f"{items[idx]['raw']} à {items[idx + 1]['raw']}"
                    items[idx]["range_text"] = rtxt
                    items[idx + 1]["range_text"] = rtxt
            items[-1].pop("_pending_range", False)

            # Determine target code / instrument from trailing text after `cursor`
            tail_norm = text_norm[cursor : cursor + 650]
            sub_skip_m = SUBDIV_SKIP_RE.match(tail_norm)
            skip_len = sub_skip_m.end() if sub_skip_m else 0
            tail_stripped = tail_norm[skip_len:]
            has_precite_after = bool(re.match(r"^\s*(?:precites?|susvises?)\b", tail_norm))

            qual = match_code_qualifier(tail_stripped, code_patterns)
            qual_end_abs = cursor + skip_len
            if qual is not None:
                # Find end of matched immediate qualifier so we can continue "X du code A, Y du code B" chains
                q_end_rel = 0
                if qual[0] == "code":
                    if EXPLICIT_CDT_RE.match(tail_stripped):
                        q_end_rel = EXPLICIT_CDT_RE.match(tail_stripped).end()  # type: ignore[union-attr]
                    else:
                        m_ann = re.match(r"^\s*de\s+l'\s*annexe\s+(?:iv|iii|ii|i)\s+au\s+code\s+general\s+des\s+impots\b", tail_stripped)
                        if m_ann:
                            q_end_rel = m_ann.end()
                        else:
                            for _, cid_p, pat_p in code_patterns:
                                if cid_p == qual[1]:
                                    pm = pat_p.match(tail_stripped)
                                    if pm:
                                        q_end_rel = pm.end()
                                        break
                elif qual[0] == "anaphora":
                    ma = ANAPHORA_CODE_RE.match(tail_stripped)
                    if ma:
                        q_end_rel = ma.end()
                qual_end_abs = cursor + skip_len + q_end_rel

            target_code_id: str | None = None
            code_explicit = False
            code_resolution = "implicit_cdt"
            jumped_qual = False

            if qual is None and first_group and (is_same_article_anaphora or has_precite_after):
                matched_codes = {seen_article_code[it["norm"]] for it in items if it["norm"] in seen_article_code}
                if len(matched_codes) == 1 and all(it["norm"] in seen_article_code for it in items):
                    target_code_id = next(iter(matched_codes))
                    code_explicit = True
                    code_resolution = "anaphora_same_article"

            if qual is None and target_code_id is None:
                all_cdt_shape = all(bool(re.match(r"^[LRD]\d{4}-", it["norm"])) for it in items)
                for qm in QUAL_TRIGGER_RE.finditer(tail_norm):
                    prefix = tail_norm[: qm.start()]
                    if not prefix.strip():
                        cand_qual = match_code_qualifier(tail_norm[qm.start() :], code_patterns)
                        if cand_qual is not None:
                            qual = cand_qual
                            break
                    elif COORD_PREFIX_RE.match(prefix):
                        if re.match(r"^\s*,\s*(?:le|la|l'|les)\b", prefix):
                            continue
                        cand_qual = match_code_qualifier(tail_norm[qm.start() :], code_patterns)
                        if cand_qual is None:
                            continue
                        # Guard 2 (enhanced): in "... <live-CDT> et à l'article / et au II de l'article / et au second alinéa de l'article ... du code Z",
                        # do NOT steal the external code across a fresh "et/ou ... article" when items are live CDT articles absent from code Z.
                        if cand_qual[0] == "code" and cand_qual[1] != CDT_CODE_ID and all(it["norm"] in cdt_live_set for it in items):
                            if re.search(r"\b(?:et|ou)\s+(?:a|au|aux|de|du|des)\b.*\barticles?\b", prefix):
                                continue
                        qual = cand_qual
                        jumped_qual = True
                        break
                if qual is None and not all_cdt_shape:
                    m_end_ana = re.search(r"^[^.;]{0,120}\b((?:du|de\s+ce)\s+meme\s+(?:code|livre)|dudit\s+(?:code|livre))\b", tail_norm)
                    if m_end_ana and "code" not in tail_norm[: m_end_ana.start()]:
                        qual = ("anaphora", "meme")
                        jumped_qual = True

            if target_code_id is not None:
                pass
            elif qual is not None:
                qkind, qval = qual
                if qkind == "non_code":
                    non_code_counts[qval] += len(items)
                    break
                elif qkind == "code":
                    target_code_id = qval
                    code_explicit = True
                    code_resolution = "explicit"
                elif qkind == "anaphora":
                    if in_quoted_amendment(m.start()):
                        non_code_counts["quoted_amendment_fragment"] += len(items)
                        break
                    if qval in ("meme", "dudit"):
                        prev = last_code_before(m.start(), prefer_external=False)
                        if prev is not None:
                            target_code_id = prev
                            code_explicit = True
                            code_resolution = f"anaphora_{qval}"
                        else:
                            # No code named anywhere earlier in the article (e.g. R1423-38 "de ce même code"):
                            # do NOT force code_explicit=True so R3_wrong_code / R3_ambiguous_code can classify it.
                            target_code_id = CDT_CODE_ID
                            code_explicit = False
                            code_resolution = "anaphora_no_antecedent"
                    else:  # "de ce code"
                        prev_ext = None
                        for mpos, cid_m in code_mentions:
                            if mpos < m.start() and m.start() - mpos <= 450:
                                prev_ext = cid_m
                        target_code_id = prev_ext if prev_ext else CDT_CODE_ID
                        code_explicit = prev_ext is not None
                        code_resolution = "anaphora_ce"
            else:
                if in_quoted_amendment(m.start()):
                    non_code_counts["quoted_amendment_fragment"] += len(items)
                    break

                if first_group and (is_same_article_anaphora or has_precite_after):
                    matched_codes = {seen_article_code[it["norm"]] for it in items if it["norm"] in seen_article_code}
                    if len(matched_codes) == 1 and all(it["norm"] in seen_article_code for it in items):
                        target_code_id = next(iter(matched_codes))
                        code_explicit = True
                        code_resolution = "anaphora_same_article"

                # Repeated mention of an external article bound earlier (exact OR inside a range like L2363-12 -> L225-28)
                if target_code_id is None:
                    ext_matches = set()
                    ok_all = True
                    for it in items:
                        if it["norm"] in cdt_live_set:
                            ok_all = False
                            break
                        c_hit = seen_article_code.get(it["norm"])
                        if c_hit is None or c_hit == CDT_CODE_ID:
                            c_hit = lookup_seen_range_code(it["norm"])
                        if c_hit is None or c_hit == CDT_CODE_ID:
                            c_hit = lookup_same_sentence_chapter_code(it["start"], it["norm"])
                        if c_hit and c_hit != CDT_CODE_ID:
                            ext_matches.add(c_hit)
                        else:
                            ok_all = False
                            break
                    if ok_all and len(ext_matches) == 1:
                        target_code_id = next(iter(ext_matches))
                        code_explicit = True
                        code_resolution = "anaphora_repeat_external"

                # Code named immediately BEFORE the article citation with zero intervening words
                if target_code_id is None and first_group and not all(re.match(r"^[LRD]\d{4}-", it["norm"]) for it in items):
                    pre_window = text_norm[max(0, m.start() - 120) : m.start()]
                    m_pre = re.search(
                        r"(?P<code_seg>(?:du|au|le)\s+(?:nouveau\s+|ancien\s+)?(?:code(?:\s+[a-z']+){1,10}|livre\s+des\s+procedures\s+fiscales))\s+"
                        r"(?:prevues?|mentionnees?|visees?|definies?|fixees?|enoncees?|figurant)\s+(?:a\s+l'|aux\s+|au\s+\w+\s+alinea\s+de\s+l')$",
                        pre_window,
                    )
                    if m_pre:
                        code_seg = m_pre.group("code_seg").strip()
                        for _, cid_p, pat_p in code_patterns:
                            pm = pat_p.match(code_seg)
                            if pm and pm.end() == len(code_seg):
                                target_code_id = cid_p
                                code_explicit = True
                                code_resolution = "preceding_code"
                                break

                if target_code_id is None and first_group and is_son_article:
                    prev_code = None
                    prev_code_pos = -1
                    for mpos, cid_m in code_mentions:
                        if mpos < m.start() and m.start() - mpos <= 250:
                            prev_code = cid_m
                            prev_code_pos = mpos
                    prev_nc = None
                    prev_nc_pos = -1
                    for mpos, k in non_code_mentions:
                        if mpos < m.start() and m.start() - mpos <= 250:
                            prev_nc = k
                            prev_nc_pos = mpos
                    if prev_nc is not None and prev_nc_pos > prev_code_pos:
                        non_code_counts[prev_nc] += len(items)
                        break
                    elif prev_code is not None:
                        target_code_id = prev_code
                        code_explicit = True
                        code_resolution = "anaphora_son"

                if target_code_id is None:
                    all_bare = all(it["pfx"] == "" for it in items)
                    if all_bare:
                        prev_nc = last_non_code_before(m.start(), window=400)
                        prev_code = None
                        for mpos, cid_m in code_mentions:
                            if mpos < m.start() and m.start() - mpos <= 250 and cid_m != CDT_CODE_ID:
                                prev_code = cid_m
                        if prev_nc is not None:
                            non_code_counts[prev_nc] += len(items)
                            break
                        elif prev_code is not None:
                            target_code_id = prev_code
                            code_explicit = True
                            code_resolution = "context_bare_code"
                        else:
                            non_code_counts["unqualified_bare_number"] += len(items)
                            break
                    else:
                        target_code_id = CDT_CODE_ID
                        code_explicit = False
                        code_resolution = "implicit_cdt"

            assert target_code_id is not None
            # Step 2.2 safety rule: when a look-ahead jumped across a coordinated phrase to an external code,
            # a number that is live in the Code du travail and absent from the code named later stays in the Code du travail.
            for idx_it, it in enumerate(items):
                eff_cid = target_code_id
                eff_explicit = code_explicit
                eff_res = code_resolution
                if (
                    jumped_qual
                    and eff_cid != CDT_CODE_ID
                    and it["norm"] in cdt_live_set
                    and it["norm"] not in live_by_code.get(eff_cid, set())
                    and it["norm"] not in inactive_by_code.get(eff_cid, {})
                ):
                    eff_cid = CDT_CODE_ID
                    eff_explicit = False
                    eff_res = "implicit_cdt"

                seen_article_code[it["norm"]] = eff_cid
                m_ch = re.match(r"^((?:LO|[LRDA])\d+-)", it["norm"])
                if m_ch and eff_cid != CDT_CODE_ID:
                    seen_chapter_in_sentence.append((it["end"], m_ch.group(1), eff_cid))
                # Record external ranges for later bare-repeat resolution (e.g. L2363-12)
                if it["is_range_start"] and idx_it + 1 < len(items) and eff_cid != CDT_CODE_ID:
                    m1 = re.match(r"^((?:LO|[LRDA])\d+-)(\d+)$", it["norm"])
                    m2 = re.match(r"^((?:LO|[LRDA])\d+-)(\d+)$", items[idx_it + 1]["norm"])
                    if m1 and m2 and m1.group(1) == m2.group(1):
                        lo_n, hi_n = int(m1.group(2)), int(m2.group(2))
                        if lo_n < hi_n and hi_n - lo_n <= 200:
                            seen_range_codes.append((m1.group(1), lo_n, hi_n, eff_cid))

                refs.append(
                    {
                        "target_code_id": eff_cid,
                        "target_num": it["norm"],
                        "target_raw": it["raw"],
                        "code_explicit": eff_explicit,
                        "code_resolution": eff_res,
                        "is_range_start": it["is_range_start"],
                        "is_range_end": it["is_range_end"],
                        "range_text": it["range_text"],
                        "start": it["start"],
                        "end": it["end"],
                        "quote": make_excerpt(text, it["start"], it["end"]),
                    }
                )

            # Check for "X du code A, Y du code B et Z du code C" continuation right after immediate code qualifier
            if qual is not None and not jumped_qual and qual_end_abs > cursor:
                cont_m = re.match(
                    r"\s*(?:,\s*(?:et|ou)\b|,|\bet\b|\bou\b)\s+(?=(?:L\.?\s*O\.?|[LRD])\.?\s*\*?\s*\d)",
                    text[qual_end_abs:],
                    re.IGNORECASE | re.UNICODE,
                )
                if cont_m:
                    group_cursor = qual_end_abs + cont_m.end()
                    first_group = False
                    continue
            break

    return refs, non_code_counts


def build_code_indexes(
    cdt_articles: list[dict[str, Any]],
    codes_data: dict[str, Any],
) -> tuple[
    dict[str, set[str]],
    dict[str, dict[str, tuple[str, str]]],
    dict[str, dict[str, tuple[str, str]]],
    dict[str, set[str]],
]:
    """
    Build per-code_id indexes at SNAPSHOT_DATE (date-based live rule):
      - live_by_code[cid] = set of normalized live article numbers
          (date_debut <= T < date_fin and etat not in {ANNULE, MODIFIE_MORT_NE})
      - future_only_by_code[cid][norm_num] = (etat, earliest_start_date)
          for numbers NOT live at T whose ONLY non-excluded versions start after T (VIGUEUR_DIFF)
      - inactive_by_code[cid][norm_num] = (best_inactive_etat, best_end_date)
          for numbers NOT live at T and NOT future_only
      - live_codes_for_num[norm_num] = set of OTHER code_ids (excluding CDT) where norm_num is live
    """
    live_by_code: dict[str, set[str]] = defaultdict(set)
    future_candidates: dict[str, dict[str, list[tuple[str, str]]]] = defaultdict(lambda: defaultdict(list))
    inactive_candidates: dict[str, dict[str, list[tuple[str, str]]]] = defaultdict(lambda: defaultdict(list))

    # 1. Code du travail
    for a in cdt_articles:
        n = norm_num(a["num"])
        if not n:
            continue
        etat = a["etat"]
        deb = a["date_debut"]
        fin = a["date_fin"]
        if is_version_live_at(etat, deb, fin, SNAPSHOT_DATE):
            live_by_code[CDT_CODE_ID].add(n)
        elif is_version_future_at(etat, deb, SNAPSHOT_DATE):
            future_candidates[CDT_CODE_ID][n].append((etat, deb))
        else:
            dt = deb if etat == "VIGUEUR_DIFF" else fin
            inactive_candidates[CDT_CODE_ID][n].append((etat, dt))

    # 2. All other codes
    for cid, entry in codes_data["codes"].items():
        canon_cid = CODE_ID_CANONICAL.get(cid, cid)
        for _art_id, tup in entry["articles"].items():
            raw_num, etat, deb, fin = tup
            n = norm_num(raw_num)
            if not n:
                continue
            if is_version_live_at(etat, deb, fin, SNAPSHOT_DATE):
                live_by_code[canon_cid].add(n)
            elif is_version_future_at(etat, deb, SNAPSHOT_DATE):
                future_candidates[canon_cid][n].append((etat, deb))
            else:
                dt = deb if etat == "VIGUEUR_DIFF" else fin
                inactive_candidates[canon_cid][n].append((etat, dt))

    future_only_by_code: dict[str, dict[str, tuple[str, str]]] = defaultdict(dict)
    for cid, num_map in future_candidates.items():
        live_set = live_by_code[cid]
        inact_map = inactive_candidates[cid]
        for n, lst in num_map.items():
            if n in live_set:
                continue
            # Future-only if there is NO past non-excluded version
            has_past = any(et not in EXCLUDED_ETATS for et, _ in inact_map.get(n, []))
            if not has_past:
                lst.sort(key=lambda x: (x[1], x[0]))
                future_only_by_code[cid][n] = (lst[0][0], lst[0][1])

    inactive_by_code: dict[str, dict[str, tuple[str, str]]] = defaultdict(dict)
    for cid, num_map in inactive_candidates.items():
        live_set = live_by_code[cid]
        fut_set = future_only_by_code[cid]
        for n, lst in num_map.items():
            if n in live_set or n in fut_set:
                continue
            lst.sort(
                key=lambda x: (
                    INACTIVE_PRIORITY.index(x[0]) if x[0] in INACTIVE_PRIORITY else 99,
                    "" if not x[1] else x[1],
                )
            )
            best_etat = lst[0][0]
            same_etat_dates = sorted([x[1] for x in lst if x[0] == best_etat and x[1]])
            best_date = same_etat_dates[-1] if same_etat_dates else ""
            inactive_by_code[cid][n] = (best_etat, best_date)

    live_codes_for_num: dict[str, set[str]] = defaultdict(set)
    for cid, nums in live_by_code.items():
        if cid == CDT_CODE_ID:
            continue
        for n in nums:
            live_codes_for_num[n].add(cid)

    return live_by_code, future_only_by_code, inactive_by_code, live_codes_for_num


def build_version_chains(cdt_articles: list[dict[str, Any]]) -> dict[tuple[str, bool], list[dict[str, Any]]]:
    """All versions of each Code du travail article, keyed by (normalised number, old-code part), oldest first."""
    chains: dict[tuple[str, bool], list[dict[str, Any]]] = defaultdict(list)
    for a in cdt_articles:
        old = bool(a["section_path"]) and "ancienne" in a["section_path"][0].lower()
        chains[(norm_num(a["num"]), old)].append(a)
    for v in chains.values():
        v.sort(key=lambda a: (a["date_debut"] or "", a["id"]))
    return chains


def first_seen_date(chain: list[dict[str, Any]], live_version: dict[str, Any], needle: str) -> str:
    """
    Start date of the first version, in the unbroken run of versions ending with the live one, whose text
    contains `needle` (a cited article number, or an outdated name). '' when the live text does not contain it.
    """
    run = [v for v in chain if (v["date_debut"] or "") <= (live_version["date_debut"] or "")]
    first = ""
    for v in reversed(run):
        t = v.get("text") or ""
        found = (find_target_in_text(t, needle) is not None) if re.match(r"^[A-Z]*\d", needle) else (needle.lower() in t.lower())
        if not found:
            break
        first = v["date_debut"] or ""
    return first


def match_redirect_clause(cid: str, tnum: str, target_end_date: str, src_num: str, first_seen: str) -> tuple[str, str]:
    """Return (clause name, why-not note). The name is '' when no reviewed clause covers this reference."""
    nature = citing_nature(src_num)
    near = ""
    for cl in REDIRECT_CLAUSES:
        for ts in cl["targets"]:
            if ts["code_id"] != cid or not str(target_end_date or "").startswith(ts["end_prefix"]):
                continue
            if "nums" in ts and tnum not in ts["nums"]:
                continue
            if "num_regex" in ts and not re.match(ts["num_regex"], tnum):
                continue
            if cl["citing_nature"] not in ("any", nature):
                near = near or f"{cl['name']} covers only {cl['citing_nature']} provisions; the source is {nature}."
                continue
            if first_seen and first_seen > cl["effective"]:
                near = near or f"Reference written on {first_seen}, after {cl['name']} took effect ({cl['effective']})."
                continue
            return cl["name"], ""
    return "", near


def match_o1_substitution(subkind: str, src_num: str, first_seen: str) -> str:
    """Name of the reviewed general substitution clause that covers this O1 row, or ''."""
    nature = citing_nature(src_num)
    for cl in O1_SUBSTITUTION_CLAUSES:
        if subkind not in cl["subkinds"] or cl["scope"] not in ("any", nature):
            continue
        if cl.get("sources") and src_num not in cl["sources"]:
            continue
        if first_seen and first_seen > cl["effective"] and not cl.get("covers_later_texts"):
            continue
        return cl["name"]
    return ""


def main() -> int:
    with gzip.open(DATA_DIR / "code_du_travail.json.gz", "rt", encoding="utf-8") as f:
        cdt_data = json.load(f)
    with gzip.open(DATA_DIR / "codes_index.json.gz", "rt", encoding="utf-8") as f:
        codes_data = json.load(f)

    cdt_articles = cdt_data["articles"]
    code_patterns, id_to_title = build_code_matcher(codes_data)
    live_by_code, future_only_by_code, inactive_by_code, live_codes_for_num = build_code_indexes(cdt_articles, codes_data)
    transfer_replacements = build_transfer_replacements(cdt_articles, codes_data, live_by_code)
    version_chains = build_version_chains(cdt_articles)

    # Compact live map per code (ignoring hyphen, space, dot) for Step 2.4 R1_typography
    compact_live_by_code: dict[str, dict[str, str]] = defaultdict(dict)
    for cid, nums in live_by_code.items():
        for n in sorted(nums):
            ck = compact_num(n)
            if ck and ck not in compact_live_by_code[cid]:
                compact_live_by_code[cid][ck] = n

    # Identify live Code du travail articles by date rule (deduplicating stale MODIFIE like R5221-22)
    live_cdt = select_live_cdt_articles(cdt_articles, SNAPSHOT_DATE)

    # N1 (Step 4.2): Duplicate live numbers in Code du travail, keyed on (parent_section, norm_num), excluding annex labels
    live_by_norm: dict[str, list[dict[str, Any]]] = defaultdict(list)
    live_by_sec_num: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for a in live_cdt:
        nn = norm_num(a["num"])
        live_by_norm[nn].append(a)
        if not nn.lower().startswith("annexe"):
            live_by_sec_num[(" > ".join(a["section_path"]), nn)].append(a)

    n1_faults: list[dict[str, Any]] = []
    for (_sec_key, n), grp in sorted(live_by_sec_num.items()):
        if len(grp) > 1:
            for i in range(len(grp) - 1):
                a1, a2 = grp[i], grp[i + 1]
                start_eq_end = (a1["date_debut"] == a1["date_fin"]) or (a2["date_debut"] == a2["date_fin"])
                n1_faults.append(
                    {
                        "family": "numbering",
                        "kind": "N1_duplicate_live",
                        "class": "numbering_duplicate",
                        "source_article_num": n,
                        "source_legiarti": a1["id"],
                        "other_legiarti": a2["id"],
                        "etat_1": a1["etat"],
                        "etat_2": a2["etat"],
                        "date_debut_1": a1["date_debut"],
                        "date_fin_1": a1["date_fin"],
                        "date_debut_2": a2["date_debut"],
                        "date_fin_2": a2["date_fin"],
                        "start_eq_end_data_error": start_eq_end,
                        "section_path_1": " > ".join(a1["section_path"]),
                        "section_path_2": " > ".join(a2["section_path"]),
                        "quote": f"Two live versions with num '{n}' in same section: {a1['id']} ({a1['etat']}) and {a2['id']} ({a2['etat']})",
                        "ref_source": "structure",
                        "how_known": "lookup checked by the Lean kernel",
                    }
                )

    # D1: Live R/D chapter prefixes
    live_rd_chapters: set[str] = set()
    live_r_chapters: set[str] = set()
    for a in live_cdt:
        n = norm_num(a["num"])
        pfx, _ = split_prefix_stem(n)
        ch = chapter_prefix_of(n)
        if ch and pfx in ("R", "D"):
            live_rd_chapters.add(ch)
            if pfx == "R":
                live_r_chapters.add(ch)

    d1_candidates: list[dict[str, Any]] = []
    d1_all_decree_calling_l: list[dict[str, Any]] = []

    # O1 compiled regexes
    o1_compiled = [(p, re.compile(p["pattern"], re.IGNORECASE | re.UNICODE)) for p in OUTDATED_PATTERNS]
    o1_candidates: list[dict[str, Any]] = []

    # References & faults
    all_refs: list[dict[str, Any]] = []
    non_code_article_ref_counts: Counter[str] = Counter()
    law_mentions_total = 0
    decree_mentions_total = 0
    ordinance_mentions_total = 0
    liens_non_code_counts: Counter[str] = Counter()

    for a in live_cdt:
        src_num = norm_num(a["num"])
        src_id = a["id"]
        text = a["text"]
        sec_path = a["section_path"]
        sec_str = " > ".join(sec_path)

        # Law/decree/ordinance mentions in prose
        law_mentions_total += len(LAW_MENTION_RE.findall(text))
        decree_mentions_total += len(DECREE_MENTION_RE.findall(text))
        ordinance_mentions_total += len(ORDINANCE_MENTION_RE.findall(text))

        # 1. Extract prose code references (skip historical concordance tables like Annexe III)
        if src_id in CONCORDANCE_TABLE_IDS:
            prose_refs, nc_counts = [], Counter()
        else:
            prose_refs, nc_counts = extract_article_references(
                text, code_patterns, live_by_code[CDT_CODE_ID], live_by_code, inactive_by_code
            )
        non_code_article_ref_counts.update(nc_counts)

        # Deduplicate prose refs per (target_code_id, target_num), keeping best metadata
        prose_by_key: dict[tuple[str, str], dict[str, Any]] = {}
        prose_codes_by_num: dict[str, set[str]] = defaultdict(set)
        for r in prose_refs:
            key = (r["target_code_id"], r["target_num"])
            prose_codes_by_num[r["target_num"]].add(r["target_code_id"])
            if key not in prose_by_key:
                prose_by_key[key] = r
            else:
                if prose_by_key[key]["is_range_end"] and not r["is_range_end"]:
                    prose_by_key[key] = r

        # 2. Extract LEGI LIENS (CITATION, sens=source), preferring label number when it differs from `num`
        liens_by_key: dict[tuple[str, str], dict[str, Any]] = {}
        liens_codes_by_num: dict[str, set[str]] = defaultdict(set)  # every official CITATION link, before the drops below
        for lk in a["liens"]:
            if lk.get("typelien") and lk.get("typelien") != "CITATION":
                continue
            if lk.get("sens") and lk.get("sens") != "source":
                continue
            nat = lk.get("naturetexte", "")
            if nat != "CODE":
                liens_non_code_counts[nat or "UNKNOWN"] += 1
                continue
            cid = CODE_ID_CANONICAL.get(lk.get("cidtexte", ""), lk.get("cidtexte", ""))
            raw_t = lk.get("num", "").strip()
            lbl_t = parse_lien_label_num(lk.get("label", ""))
            if lbl_t and norm_num(lbl_t) != norm_num(raw_t):
                raw_t = lbl_t
            if not cid or not raw_t:
                continue
            tnum = norm_num(raw_t)
            if not tnum:
                continue
            liens_codes_by_num[tnum].add(cid)
            # Drop stale LIENS-only if prose binds the exact same number to another code (e.g. R5142-3 -> R242-1)
            if (cid, tnum) not in prose_by_key and tnum in prose_codes_by_num and cid not in prose_codes_by_num[tnum]:
                continue
            # Drop stale LIENS-only L<stem> when prose already cites LO<stem> in the same code (e.g. R3243-1 -> CSS LO111-4)
            lpfx, lstem = split_prefix_stem(tnum)
            if lpfx == "L" and (cid, "LO" + lstem) in prose_by_key:
                continue
            key = (cid, tnum)
            if key not in liens_by_key:
                liens_by_key[key] = lk

        # 3. Merge prose and LIENS
        merged_keys = sorted(set(prose_by_key.keys()) | set(liens_by_key.keys()))
        is_ancienne_src = bool(sec_path and "ancienne" in sec_path[0].lower())
        text_norm_art = strip_accents(text).lower().replace("’", "'")
        _, deleted_spans_art = find_quoted_amendment_spans(text)

        for cid, tnum in merged_keys:
            in_prose = (cid, tnum) in prose_by_key
            in_liens = (cid, tnum) in liens_by_key
            pr = prose_by_key.get((cid, tnum))
            lk = liens_by_key.get((cid, tnum))
            if in_prose and in_liens:
                ref_source = "both"
                quote = pr["quote"]
            elif in_prose:
                ref_source = "text"
                quote = pr["quote"]
            else:
                # Step 2.1: Search the number in article text before labelling "LIENS only"
                hit_span = None if src_id in CONCORDANCE_TABLE_IDS else find_target_in_text(text, tnum)
                if hit_span is not None:
                    # Ignore if it only sits inside a decree title or deleted-words quote
                    if any(lo <= hit_span[0] < hi for lo, hi in deleted_spans_art) or is_in_decree_or_law_title(text_norm_art, hit_span[0]):
                        continue
                    ref_source = "both"
                    quote = make_excerpt(text, hit_span[0], hit_span[1])
                else:
                    ref_source = "LIENS"
                    quote = lk.get("label", "") if lk else ""

            code_explicit = pr["code_explicit"] if pr else True
            code_resolution = pr["code_resolution"] if pr else ("both_text_fallback" if ref_source == "both" else "legi_lien")
            is_range_start = pr["is_range_start"] if pr else False
            is_range_end = pr["is_range_end"] if pr else False
            range_text = pr["range_text"] if pr else ""

            # Classify resolution / fault kind (Step 2.4, 2.5, 2.6 order)
            live_set = live_by_code.get(cid, set())
            fut_map = future_only_by_code.get(cid, {})
            inact_map = inactive_by_code.get(cid, {})
            pfx, stem = split_prefix_stem(tnum)

            status = "resolved"
            target_etat = "LIVE"
            target_end_date = ""
            replacement = ""
            note = ""

            if tnum in live_set:
                status = "resolved"
                target_etat = "LIVE"
            elif tnum in fut_map:
                status = "R0_not_yet_in_force"
                target_etat, target_end_date = fut_map[tnum]
                note = f"Target exists only as future version ({target_etat}, starts {target_end_date})."
            elif tnum in inact_map:
                # Step 2.6: Test the twin at the other level (R <-> D) BEFORE R2
                rd_twin = ""
                if pfx in ("R", "D"):
                    cand_twin = ("D" if pfx == "R" else "R") + stem
                    if cand_twin in live_set:
                        rd_twin = cand_twin
                if rd_twin:
                    status = "R3_wrong_level"
                    target_etat, target_end_date = inact_map[tnum]
                    replacement = rd_twin
                    note = f"Level twin {rd_twin} is live in {id_to_title.get(cid, cid)} (old {tnum} is {target_etat} {target_end_date})."
                elif (
                    cid == CDT_CODE_ID
                    and not code_explicit
                    and not is_ancienne_src
                    and re.match(r"^[LRD]\d{3}-", tnum)
                    and tnum in live_codes_for_num
                ):
                    # Step 2.5: No code named, pre-2008 3-digit number dead in CDT and live in another code
                    # (a Lean-checked status; the official links only refine the class, in Step 3 below).
                    other_cids = sorted(live_codes_for_num[tnum])
                    other_names = [id_to_title.get(c, c) for c in other_cids]
                    status = "R3_ambiguous_code"
                    target_etat, target_end_date = inact_map[tnum]
                    note = (
                        f"No code named; old 3-digit CDT target is {target_etat} ({target_end_date}) "
                        f"while live in: {'; '.join(other_names[:5])}."
                    )
                else:
                    status = "R2_repealed"
                    target_etat, target_end_date = inact_map[tnum]
                    replacement = transfer_replacements.get((cid, tnum), "")
                    notes_parts = []
                    if replacement:
                        notes_parts.append(f"Moved/replaced by {replacement}.")
                    if is_range_end:
                        notes_parts.append(f"Range endpoint ({range_text}); weaker than a standalone repealed reference.")
                    note = " ".join(notes_parts)
            else:
                # Not in live, future, or inactive of target code
                # 1. Check wrong level across all prefixes (including bare "" for Code pénal / CPC)
                alt_levels_live = []
                for alt_p in ("L", "R", "D", "A", ""):
                    if alt_p != pfx and (alt_p + stem) in live_set:
                        alt_levels_live.append(alt_p + stem)

                if alt_levels_live:
                    status = "R3_wrong_level"
                    target_etat = "MISSING_AT_LEVEL"
                    replacement = alt_levels_live[0]
                    note = f"Exists live at different level in {id_to_title.get(cid, cid)}: {', '.join(alt_levels_live)}"
                else:
                    # 2. Step 2.4: Typography lookup ignoring hyphen, space, and dot BEFORE R1_missing
                    typo_hit = compact_live_by_code.get(cid, {}).get(compact_num(tnum), "")
                    if typo_hit and typo_hit != tnum:
                        status = "R1_typography"
                        target_etat = "TYPOGRAPHY"
                        replacement = typo_hit
                        note = f"Typography mismatch (hyphen/space/dot); live target is {typo_hit} in {id_to_title.get(cid, cid)}."
                    else:
                        # 3. Check one-digit typo against source chapter before R3_wrong_code
                        src_ch_typo = (
                            is_one_digit_source_chapter_typo(src_num, tnum, live_by_code[CDT_CODE_ID])
                            if cid == CDT_CODE_ID and not code_explicit
                            else ""
                        )
                        if src_ch_typo:
                            status = "R1_missing"
                            target_etat = "MISSING"
                            replacement = src_ch_typo
                            note = f"Likely 1-digit chapter typo for live {src_ch_typo} in source chapter."
                        elif cid == CDT_CODE_ID and not code_explicit and tnum in live_codes_for_num:
                            other_cids = sorted(live_codes_for_num[tnum])
                            other_names = [id_to_title.get(c, c) for c in other_cids]
                            status = "R3_wrong_code"
                            target_etat = "LIVE_IN_OTHER_CODE"
                            note = f"Bare citation (no code named) exists live in: {'; '.join(other_names[:5])}"
                        else:
                            status = "R1_missing"
                            target_etat = "MISSING"
                            if is_range_end:
                                note = f"Range endpoint ({range_text})."

            # Step 3: legal redirect and source checks, from the reviewed tables in tools/legal_tables.py.
            #   A written clause ("les références ... sont remplacées par les références aux dispositions
            #   correspondantes ...") redirects a reference when the target is in the clause's target set, the citing
            #   provision has the nature the clause names, and the reference was already in the source text when the
            #   clause took effect (first_seen). Old-code sources still in force keep their wording frozen
            #   (Ord. 2007-329 art. 13 / Décret 2008-244 art. 10): their other dead references are frozen_holdover.
            #   Old-code sources that no keep clause keeps are source_not_in_force (DILA state error).
            first_seen = ""
            written_note = ""
            redirect_note = ""
            redirected_by_law = ""
            if status != "resolved" and ref_source != "LIENS":
                first_seen = first_seen_date(version_chains.get((src_num, is_ancienne_src), []), a, tnum)
                # A deferred amendment counts from the day it was enacted, not the day it took effect.
                written, written_note = ENACTED_BEFORE_START.get((src_num, first_seen), (first_seen, ""))
                redirected_by_law, redirect_note = match_redirect_clause(cid, tnum, target_end_date, src_num, written)
            src_not_in_force = SOURCE_NOT_IN_FORCE.get(src_num, "") if is_ancienne_src else ""
            override = ROW_OVERRIDES.get((src_id, cid, tnum))
            rep_fix = REPLACEMENT_OVERRIDES.get((src_id, cid, tnum))
            if rep_fix is not None:
                replacement, note = rep_fix
            frozen_holdover = ""
            if is_ancienne_src and not redirected_by_law and not src_not_in_force:
                frozen_holdover = "Ordonnance n° 2007-329, art. 13" if src_num.startswith("L") else "Décret n° 2008-244, art. 10"

            # R3_ambiguous_code: the official CITATION links of the same article say which code the bare citation
            # means. A link to the Code du travail number confirms the dead CDT target; a link to another code where
            # the number is live means the text only lacks the code name (wrong_code).
            ambiguous_lien_other: list[str] = []
            if status == "R3_ambiguous_code" and not in_liens:
                ambiguous_lien_other = sorted(
                    c for c in liens_codes_by_num.get(tnum, ()) if c in live_codes_for_num.get(tnum, ())
                )

            historical_on_purpose = bool(
                re.search(
                    r"(?:dans\s+(?:sa|leur)\s+r[eé]daction\s+(?:ant[eé]rieure|issue\s+d|en\s+vigueur|r[eé]sultant\s+d|applicable)|"
                    r"en\s+vigueur\s+(?:avant\s+le|ant[eé]rieurement|au\s+\d|jusqu['’]au|à\s+la\s+date)|"
                    r"ant[eé]rieurement\s+à\s+l['’]entr[eé]e\s+en\s+vigueur|"
                    r"avant\s+l['’]entr[eé]e\s+en\s+vigueur)",
                    quote,
                    re.IGNORECASE | re.UNICODE,
                )
            )

            if status == "resolved":
                fault_class = "resolved"
            elif ref_source == "LIENS":
                fault_class = "liens_metadata_rot"
            elif override:
                fault_class = override[0]
            elif src_not_in_force:
                fault_class = "source_not_in_force"
            elif historical_on_purpose:
                fault_class = "historical_on_purpose"
            elif status == "R0_not_yet_in_force":
                fault_class = "not_yet_in_force"
            elif redirected_by_law:
                fault_class = "redirected_by_law"
            elif frozen_holdover:
                fault_class = "frozen_holdover"
            elif status == "R1_typography":
                fault_class = "typography_fault"
            elif status in ("R1_missing", "R2_repealed"):
                fault_class = "confirmed_fault"
            elif status == "R3_wrong_level":
                fault_class = "wrong_level"
            elif status == "R3_wrong_code":
                fault_class = "wrong_code"
            elif status == "R3_ambiguous_code" and in_liens:
                fault_class = "confirmed_fault"
            elif status == "R3_ambiguous_code" and ambiguous_lien_other:
                fault_class = "wrong_code"
            elif status == "R3_ambiguous_code":
                fault_class = "ambiguous_code"
            else:
                fault_class = status
            # Keep the legal-basis columns in step with the final class.
            if fault_class != "redirected_by_law":
                redirected_by_law = ""
            if fault_class != "frozen_holdover":
                frozen_holdover = ""
            basis = ""
            if fault_class == "source_not_in_force":
                basis = src_not_in_force or (override[1] if override else "")
            elif override:
                basis = override[1]
            elif status == "R3_ambiguous_code" and fault_class == "confirmed_fault":
                basis = "The official link of this article names the dead Code du travail article." + (
                    " Not redirected: " + redirect_note if redirect_note else ""
                )
            elif status == "R3_ambiguous_code" and fault_class == "wrong_code":
                basis = (
                    f"The official link of this article names {id_to_title.get(ambiguous_lien_other[0], ambiguous_lien_other[0])}, "
                    "where the number is live; the text names no code."
                )
            elif fault_class in ("confirmed_fault", "wrong_level") and redirect_note:
                basis = "Not redirected: " + redirect_note
            elif fault_class == "redirected_by_law" and written_note:
                basis = written_note

            all_refs.append(
                {
                    "source_article_num": src_num,
                    "source_legiarti": src_id,
                    "source_section_path": sec_path,
                    "target_code_id": cid,
                    "target_code_title": id_to_title.get(cid, cid),
                    "target_num": tnum,
                    "ref_source": ref_source,
                    "code_explicit": code_explicit,
                    "code_resolution": code_resolution,
                    "is_range_start": is_range_start,
                    "is_range_end": is_range_end,
                    "range_text": range_text,
                    "status": status,
                    "class": fault_class,
                    "target_etat": target_etat,
                    "target_end_date": target_end_date,
                    "replacement": replacement,
                    "redirected_by_law": redirected_by_law,
                    "frozen_holdover": frozen_holdover,
                    "historical_on_purpose": historical_on_purpose,
                    "first_seen": first_seen,
                    "legal_basis": basis,
                    "quote": quote,
                    "note": note,
                }
            )

        # 4. O1 (Step 4.1): Outdated names in live text
        # Skip concordance tables (Annexe III) and Partie législative ancienne (repealed by Ord. 2007-329 art. 12 I)
        is_leg_ancienne_src = bool(sec_path and "législative ancienne" in sec_path[0].lower())
        if src_id not in CONCORDANCE_TABLE_IDS and not is_leg_ancienne_src:
            for pat_info, rx in o1_compiled:
                for om in rx.finditer(text):
                    o1_sub = match_o1_substitution(
                        pat_info["id"], src_num,
                        first_seen_date(version_chains.get((src_num, bool(sec_path) and "ancienne" in sec_path[0].lower()), []), a, om.group(0)),
                    )
                    o1_fix = O1_ROW_OVERRIDES.get((src_id, pat_info["id"]))
                    o1_candidates.append(
                        {
                            "family": "outdated",
                            "kind": pat_info["id"],
                            "class": "outdated_substituted_by_law" if o1_sub else "outdated_candidate",
                            "outdated_label": pat_info["label"],
                            "replacement": o1_fix[0] if o1_fix else pat_info["replacement"],
                            "note": o1_fix[1] if o1_fix else "",
                            "legal_source": pat_info["source"],
                            "source_article_num": src_num,
                            "source_legiarti": src_id,
                            "section_path": sec_str,
                            "matched_text": om.group(0),
                            "substituted_by_law": o1_sub,
                            "quote": make_excerpt(text, om.start(), om.end(), radius=120),
                            "ref_source": "text",
                            "how_known": "mechanical candidate",
                        }
                    )
                    break  # One row per (article, outdated pattern) so repeated occurrences don't flood counts

    # 5. D1 (Step 4.3): Decree coherence for live modern L articles
    # First build maps of which live L articles (and chapters) are cited by live R/D articles in other chapters
    l_cited_by_rd: dict[str, set[str]] = defaultdict(set)
    chapter_cited_by_same_livre_rd: dict[str, set[str]] = defaultdict(set)
    for r in all_refs:
        if r["target_code_id"] == CDT_CODE_ID and r["source_article_num"].startswith(("R", "D")):
            tnum = r["target_num"]
            if tnum.startswith("L"):
                l_cited_by_rd[tnum].add(r["source_article_num"])
                tch = chapter_prefix_of(tnum)
                sch = chapter_prefix_of(r["source_article_num"])
                if tch and sch and len(tch) == 4 and len(sch) == 4 and tch[:2] == sch[:2]:
                    chapter_cited_by_same_livre_rd[tch].add(r["source_article_num"])

    live_rd_titres = {c[:3] for c in live_rd_chapters if len(c) == 4}
    live_rd_livres = {c[:2] for c in live_rd_chapters if len(c) == 4}
    live_rd_parties = {c[:1] for c in live_rd_chapters if len(c) == 4}

    for a in live_cdt:
        src_num = norm_num(a["num"])
        src_id = a["id"]
        text = a["text"]
        sec_path = a["section_path"]
        sec_str = " > ".join(sec_path)
        is_ancienne_src = bool(sec_path and "ancienne" in sec_path[0].lower())
        if is_ancienne_src:
            continue
        src_pfx, _ = split_prefix_stem(src_num)
        src_ch = chapter_prefix_of(src_num)
        if src_pfx != "L" or not src_ch:
            continue
        dm = DECREE_CALL_RE.search(text)
        if not dm:
            continue
        is_ce = bool(re.search(r"Conseil\s+d['’][EÉ]tat", dm.group(0), re.IGNORECASE))
        cited_elsewhere = sorted(l_cited_by_rd.get(src_num, set()))
        has_rd_in_ch = src_ch in live_rd_chapters
        rec = {
            "source_article_num": src_num,
            "source_legiarti": src_id,
            "chapter_prefix": src_ch,
            "decree_kind": "décret en Conseil d'Etat" if is_ce else "décret",
            "section_path": sec_str,
            "quote": make_excerpt(text, dm.start(), dm.end(), radius=110),
            "has_live_rd_in_chapter": has_rd_in_ch,
            "has_live_r_in_chapter": src_ch in live_r_chapters,
            "cited_by_live_rd": cited_elsewhere,
        }
        d1_all_decree_calling_l.append(rec)
        # Drop if same chapter has live R/D OR if this L article is cited by a live R/D article of another chapter
        if has_rd_in_ch or cited_elsewhere:
            continue

        # Distinguish strong vs weak mechanical candidates by general structural signals
        weak_reasons: list[str] = []
        txt_norm_d = strip_accents(text).lower()
        q_norm_d = strip_accents(rec["quote"]).lower()
        if re.search(r"\bdu\s+present\s+titre\b", q_norm_d) and len(src_ch) == 4 and src_ch[:3] in live_rd_titres:
            weak_reasons.append(f"Decree scope is 'présent titre' and live R/D articles exist in titre {src_ch[:3]}.")
        if re.search(r"\bdu\s+present\s+livre\b", q_norm_d) and len(src_ch) == 4 and src_ch[:2] in live_rd_livres:
            weak_reasons.append(f"Decree scope is 'présent livre' and live R/D articles exist in livre {src_ch[:2]}.")
        if re.search(r"\bde\s+la\s+presente\s+partie\b", q_norm_d) and len(src_ch) == 4 and src_ch[:1] in live_rd_parties:
            weak_reasons.append(f"Decree scope is 'présente partie' and live R/D articles exist in partie {src_ch[:1]}.")
        if (
            re.search(r"\bdu\s+present\s+chapitre\b", q_norm_d)
            and src_ch in chapter_cited_by_same_livre_rd
        ):
            ex_rd = sorted(chapter_cited_by_same_livre_rd[src_ch])[:4]
            weak_reasons.append(
                f"Other L.{src_ch}-* articles are cited by live R/D in the same livre ({', '.join(ex_rd)})."
            )
        if (
            (
                re.search(r"\bpar\s+decret\s+ou\s+par\s+voie\s+de\s+convention\b", q_norm_d)
                or re.search(r"\ba\s+defaut\s+de\s+stipulation\s+conventionnelle\b", txt_norm_d)
                or re.search(r"\bpeuvent\s+etre\s+(?:completees|adaptees)\s+(?:ou\s+\w+\s+)?par\s+decret\b", q_norm_d)
            )
            and len(src_ch) == 4
            and (src_ch[:3] in live_rd_titres or src_ch[:1] in live_rd_parties)
        ):
            weak_reasons.append("Optional/fallback or shared-sector decree wording; implementing R/D may sit in a sibling chapter.")

        d1_class = "weak_decree_candidate" if weak_reasons else "decree_candidate"
        base_note = f"No live R.{src_ch}-* or D.{src_ch}-* article exists in chapter {src_ch} and no live R/D article cites {src_num}."
        full_note = f"{base_note} Weak candidate: {' '.join(weak_reasons)}" if weak_reasons else base_note

        d1_candidates.append(
            {
                "family": "decree_coherence",
                "kind": "D1_missing_decree_chapter",
                "class": d1_class,
                "source_article_num": src_num,
                "source_legiarti": src_id,
                "chapter_prefix": src_ch,
                "decree_kind": rec["decree_kind"],
                "section_path": sec_str,
                "quote": rec["quote"],
                "ref_source": "text",
                "how_known": "mechanical candidate",
                "note": full_note,
            }
        )

    # Print summary statistics
    ref_status_counts = Counter(r["status"] for r in all_refs)
    ref_class_counts = Counter(r["class"] for r in all_refs if r["status"] != "resolved")
    ref_source_counts = Counter(r["ref_source"] for r in all_refs)
    fault_by_status_src = Counter((r["status"], r["ref_source"]) for r in all_refs if r["status"] != "resolved")
    fault_by_code = Counter((r["status"], r["target_code_title"]) for r in all_refs if r["status"] != "resolved")

    print("=== ANALYSIS SUMMARY ===")
    print(f"Live CDT articles: {len(live_cdt):,} (unique norm nums: {len(live_by_norm):,})")
    print(f"Total code references (text + LIENS merged): {len(all_refs):,}")
    print(f"  By ref_source: {dict(ref_source_counts)}")
    print(f"  By status:     {dict(ref_status_counts)}")
    print(f"  Faults by class: {dict(ref_class_counts)}")
    print(f"  Faults by (status, ref_source): {dict(fault_by_status_src)}")
    print(f"  Top 20 faults by (status, target_code): {fault_by_code.most_common(20)}")
    print(f"Non-code article refs skipped: {dict(non_code_article_ref_counts)}")
    print(f"Prose mentions: laws={law_mentions_total:,}, decrees={decree_mentions_total:,}, ordinances={ordinance_mentions_total:,}")
    print(f"LIENS non-code citations: {dict(liens_non_code_counts)}")
    print(f"N1 duplicate live faults: {len(n1_faults)}")
    print(f"O1 outdated name candidates: {len(o1_candidates)} | breakdown: {dict(Counter(x['kind'] for x in o1_candidates))}")
    d1_class_counts = Counter(x["class"] for x in d1_candidates)
    print(f"D1 decree-calling L articles: {len(d1_all_decree_calling_l)} -> candidates: {len(d1_candidates)} ({dict(d1_class_counts)})")

    out = {
        "snapshot_date": SNAPSHOT_DATE,
        "last_increment": cdt_data["last_increment"],
        "counts": {
            "cdt_total_versions": len(cdt_articles),
            "cdt_live_versions": len(live_cdt),
            "cdt_live_unique_nums": len(live_by_norm),
            "cdt_etats": dict(Counter(a["etat"] for a in cdt_articles)),
            "other_codes_count": codes_data["code_count"],
            "other_codes_versions": codes_data["total_article_versions"],
            "refs_total": len(all_refs),
            "refs_by_source": dict(ref_source_counts),
            "refs_by_status": dict(ref_status_counts),
            "ref_faults_by_class": dict(ref_class_counts),
            "non_code_article_refs": dict(non_code_article_ref_counts),
            "prose_law_mentions": law_mentions_total,
            "prose_decree_mentions": decree_mentions_total,
            "prose_ordinance_mentions": ordinance_mentions_total,
            "liens_non_code": dict(liens_non_code_counts),
            "n1_count": len(n1_faults),
            "o1_count": len(o1_candidates),
            "d1_decree_calling_l_count": len(d1_all_decree_calling_l),
            "d1_missing_chapter_count": len(d1_candidates),
            "d1_by_class": dict(d1_class_counts),
        },
        "all_refs": all_refs,
        "n1_faults": n1_faults,
        "o1_candidates": o1_candidates,
        "d1_all_decree_calling_l": d1_all_decree_calling_l,
        "d1_candidates": d1_candidates,
        "live_rd_chapters": sorted(live_rd_chapters),
        "id_to_title": id_to_title,
    }
    with gzip.open(DATA_DIR / "analysis.json.gz", "wt", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"\nWrote {DATA_DIR / 'analysis.json.gz'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
