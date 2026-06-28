import re
from typing import Any, Dict, List, Set

from learning_db import get_connection


SENSITIVE_TERMS = ["gesundheit", "krankheit", "persoenlichkeitstest", "leistungsdiagnose", "eignungsdiagnose"]
GENERIC_GAP_TERMS = {
    "besser",
    "erfahrung",
    "kenntnisse",
    "kompetenz",
    "kompetenzen",
    "lernen",
    "mit",
    "noch",
    "schulung",
    "umgang",
    "und",
}


def review_plan(plan: Dict[str, Any]) -> Dict[str, Any]:
    warnings: List[str] = []
    catalog_ids = _catalog_training_ids()

    recommended = plan["mandatory_trainings"] + plan["optional_trainings"]

    for item in recommended:
        if not item.get("reason"):
            warnings.append(f"Empfehlung ohne Begruendung: {item.get('title')}")
        if item["training_id"] not in catalog_ids:
            warnings.append(f"Training nicht im Katalog: {item.get('title')}")

    if plan["missing_competencies"]:
        for competency in plan["missing_competencies"]:
            warnings.append(
                "Für die Kompetenz "
                f"'{competency['name']}' wurde keine passende Schulung im Katalog gefunden. "
                "Eine manuelle Prüfung durch HR ist erforderlich."
            )

    for gap in _unmatched_gap_phrases(plan.get("employee", {}).get("competency_gaps", "")):
        warnings.append(
            "Für die eingegebene Kompetenzlücke "
            f"'{gap}' wurde keine passende Schulung im Katalog gefunden. "
            "Eine manuelle Prüfung durch HR ist erforderlich."
        )

    text = " ".join(str(plan).lower().split())
    for term in SENSITIVE_TERMS:
        if term in text:
            warnings.append(f"Moeglich sensible oder unnoetige Aussage gefunden: {term}")

    if "HR-Review und finale Entscheidung" not in text and "finale entscheidung" not in text:
        warnings.append("Finale HR-Entscheidung ist nicht ausreichend kenntlich gemacht")

    return {
        "status": "warnings" if warnings else "passed",
        "warnings": warnings,
        "manual_hr_review_required": True,
        "governance_note": (
            "Der Review prueft, ob Kompetenzluecken ohne passende Schulung im Katalog verbleiben. "
            "Empfehlungen unterstuetzen HR und sind keine automatische Entscheidung ueber Eignung, Leistung oder Beschaeftigung."
        ),
    }


def _catalog_training_ids() -> Set[int]:
    with get_connection() as conn:
        rows = conn.execute("SELECT id FROM trainings").fetchall()
        return {row["id"] for row in rows}


def _unmatched_gap_phrases(gap_text: str) -> List[str]:
    phrases = _split_gap_phrases(gap_text)
    if not phrases:
        return []
    catalog_text = _catalog_search_text()
    return [phrase for phrase in phrases if not _phrase_matches_catalog(phrase, catalog_text)]


def _split_gap_phrases(gap_text: str) -> List[str]:
    parts = re.split(r"[,;/]|\bund\b|\boder\b", gap_text, flags=re.IGNORECASE)
    return [part.strip(" .:-") for part in parts if part.strip(" .:-")]


def _phrase_matches_catalog(phrase: str, catalog_text: str) -> bool:
    tokens = [
        token
        for token in re.findall(r"[a-z0-9äöüß]+", phrase.lower())
        if len(token) > 2 and token not in GENERIC_GAP_TERMS
    ]
    if not tokens:
        return True
    return any(token in catalog_text for token in tokens)


def _catalog_search_text() -> str:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT c.name AS competency_name, c.description AS competency_description, t.title, t.description
            FROM competencies c
            LEFT JOIN competency_training_map ctm ON ctm.competency_id = c.id
            LEFT JOIN trainings t ON t.id = ctm.training_id AND t.booking_status != 'archived'
            """
        ).fetchall()
    values = []
    for row in rows:
        values.extend(str(row[key] or "") for key in row.keys())
    return " ".join(values).lower()
