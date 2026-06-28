import json
import os
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Set
from urllib import request

from mcp_tools.cornerstone_mock import search_cornerstone_trainings


NEGATIVE_SKILL_TERMS = {"keine", "kein", "kaum", "wenig", "grundkenntnisse", "anfanger", "anfaenger", "unsicher"}
POSITIVE_SKILL_TERMS = {
    "gut",
    "sehr",
    "stark",
    "fortgeschritten",
    "erfahren",
    "erfahrung",
    "beherrscht",
    "sicher",
    "kennt",
    "kann",
    "vorhanden",
    "profi",
    "expert",
    "experte",
    "advanced",
}
GENERIC_SKILL_TOKENS = {
    "aber",
    "aktuell",
    "bei",
    "der",
    "die",
    "das",
    "ein",
    "eine",
    "fuer",
    "hat",
    "im",
    "in",
    "mit",
    "noch",
    "oder",
    "sehr",
    "und",
    "von",
    "zu",
    "grundlagen",
    "grundlage",
    "prozess",
    "prozesse",
    "skills",
    "basics",
    "training",
    "schulung",
    "kenntnisse",
    "kompetenz",
    "kompetenzen",
}


def match_trainings(role_profile: Dict[str, Any], current_skills: str = "") -> Dict[str, Any]:
    candidate_matches = _match_trainings_locally(role_profile, current_skills)
    if os.getenv("DISABLE_LLM_FOR_TESTS") == "1":
        return candidate_matches
    return _evaluate_matches_with_llm(role_profile, current_skills, candidate_matches)


def _match_trainings_locally(role_profile: Dict[str, Any], current_skills: str = "") -> Dict[str, Any]:
    competencies = role_profile["competencies"]
    trainings = search_cornerstone_trainings(competencies, role_profile)

    by_competency: Dict[int, List[Dict[str, Any]]] = {}
    for training in trainings:
        by_competency.setdefault(training["competency_id"], []).append(training)

    recommendations = []
    purchase_recommendations = []
    missing_competencies = []
    skipped_due_to_existing_skills = []
    for competency in competencies:
        matches = by_competency.get(competency["id"], [])
        if not matches:
            missing_competencies.append(competency)
            continue

        available_matches = [item for item in matches if item.get("booking_status", "available") == "available"]
        selected = available_matches[0] if available_matches else matches[0]
        recommendation = _build_recommendation(selected, competency, role_profile)
        if _skill_text_covers_recommendation(current_skills, competency, selected):
            skipped_due_to_existing_skills.append(
                {
                    **recommendation,
                    "priority": "niedrig",
                    "reason": (
                        f"Nicht erneut empfohlen: Im Skill-Text wurden bereits passende Vorkenntnisse zur Schulung "
                        f"{recommendation['title']} erkannt. HR kann das bei Bedarf validieren."
                    ),
                }
            )
            continue

        if recommendation["booking_status"] != "available":
            purchase_recommendations.append(recommendation)
        else:
            recommendations.append(recommendation)

        for match in matches:
            if match["id"] == selected["id"] or match.get("booking_status", "available") == "available":
                continue
            purchase_recommendations.append(_build_recommendation(match, competency, role_profile))

    unique_recommendations = _deduplicate_by_training_id(recommendations)
    return {
        "mandatory_trainings": [],
        "optional_trainings": unique_recommendations,
        "purchase_recommendations": _deduplicate_by_training_id(purchase_recommendations),
        "missing_competencies": missing_competencies,
        "skipped_due_to_existing_skills": _deduplicate_by_training_id(skipped_due_to_existing_skills),
    }


def _evaluate_matches_with_llm(
    role_profile: Dict[str, Any],
    skill_context: str,
    candidate_matches: Dict[str, Any],
) -> Dict[str, Any]:
    api_key = _get_openai_api_key()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY fehlt. Onboarding-Schulungsempfehlungen muessen vom LLM bewertet werden.")

    candidates = _deduplicate_by_training_id(
        candidate_matches["mandatory_trainings"]
        + candidate_matches["optional_trainings"]
        + candidate_matches["purchase_recommendations"]
        + candidate_matches.get("skipped_due_to_existing_skills", [])
    )
    if not candidates:
        return candidate_matches

    prompt = {
        "role_profile": {
            "name": role_profile["name"],
            "department": role_profile["department"],
            "description": role_profile["description"],
            "competencies": [
                {
                    "name": item["name"],
                    "description": item["description"],
                    "category": item["category"],
                }
                for item in role_profile["competencies"]
            ],
        },
        "skill_context": skill_context,
        "candidate_trainings": [
            {
                "training_id": item["training_id"],
                "title": item["title"],
                "description": item["description"],
                "booking_status": item["booking_status"],
                "competency": item["competency"]["name"],
            }
            for item in candidates
        ],
        "task": (
            "Bewerte jede candidate_training fuer einen HR-Onboarding-Plan. "
            "Die Rolle liefert nur Kompetenzbedarf, keine feste Schulungszuordnung. "
            "skill_context enthaelt vorhandene Fähigkeiten und Kompetenzlücken der Person. "
            "Empfiehl eine Schulung, wenn sie eine relevante Kompetenz der Rolle, eine Kompetenzlücke oder einen echten Onboarding-Bedarf abdeckt. "
            "Entscheide skip nur, wenn skill_context klar zeigt, dass die Person den konkreten Inhalt bereits sicher beherrscht. "
            "Eine fehlende Luecke im skill_context ist kein Grund fuer skip. "
            "Wenn skill_context eine Luecke oder Unsicherheit nennt, entscheide recommend, sofern die Schulung passt. "
            "Bewerte auch noch nicht gekaufte Schulungen fachlich; diese bleiben HR-Pruefempfehlungen. "
            "Gib fuer jede Entscheidung eine konkrete deutsche Begruendung mit Bezug auf Rolle, Kompetenzprofil, Skills/Luecken und Schulungsbeschreibung. "
            "Antworte nur als JSON: "
            "{\"decisions\": [{\"training_id\": 123, \"decision\": \"recommend\", \"reason\": \"...\"}]}. "
            "decision ist entweder recommend oder skip. Keine weiteren Erklärungen."
        ),
    }
    payload = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        "input": [
            {
                "role": "system",
                "content": (
                    "Du bist ein HR-Learning-Recommendation-Agent. Du entscheidest nicht automatisch ueber Menschen, "
                    "sondern bewertest Schulungsvorschlaege als HR-Entscheidungshilfe. Du darfst keine Schulungen erfinden."
                ),
            },
            {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
        ],
        "temperature": 0,
    }

    try:
        http_request = request.Request(
            "https://api.openai.com/v1/responses",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with request.urlopen(http_request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))
        content = _extract_response_text(data)
        decisions = _parse_llm_training_decisions(_parse_json_object(content))
        return _apply_llm_decisions(candidate_matches, candidates, decisions)
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError(f"LLM-Onboarding-Recommendation-Agent konnte keine Empfehlungen bewerten: {exc}") from exc


def _parse_json_object(content: str) -> Dict[str, Any]:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        start = content.find("{")
        end = content.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise
        return json.loads(content[start : end + 1])


def _get_openai_api_key() -> str:
    if os.getenv("OPENAI_API_KEY"):
        return os.getenv("OPENAI_API_KEY", "")

    for path in [
        Path(__file__).resolve().parents[1] / ".env",
        Path(__file__).resolve().parents[2] / ".env.local",
    ]:
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            if key.strip() == "OPENAI_API_KEY":
                return value.strip().strip('"').strip("'")
    return ""


def _extract_response_text(data: Dict[str, Any]) -> str:
    if isinstance(data.get("output_text"), str):
        return data["output_text"]
    for output in data.get("output", []):
        for content in output.get("content", []):
            if content.get("type") in {"output_text", "text"} and isinstance(content.get("text"), str):
                return content["text"]
    return "{}"


def _parse_llm_training_decisions(parsed: Dict[str, Any]) -> Dict[int, Dict[str, str]]:
    decisions: Dict[int, Dict[str, str]] = {}
    for item in parsed.get("decisions", []):
        if not isinstance(item, dict) or "training_id" not in item:
            continue
        decision = str(item.get("decision", "")).strip().lower()
        if decision not in {"recommend", "skip"}:
            continue
        decisions[int(item["training_id"])] = {
            "decision": decision,
            "reason": str(item.get("reason", "")).strip(),
        }
    return decisions


def _apply_llm_decisions(
    candidate_matches: Dict[str, Any],
    candidates: List[Dict[str, Any]],
    decisions: Dict[int, Dict[str, str]],
) -> Dict[str, Any]:
    if not decisions:
        return candidate_matches

    optional_trainings = []
    purchase_recommendations = []
    skipped_due_to_existing_skills = []
    locally_skipped_ids = {
        item["training_id"] for item in candidate_matches.get("skipped_due_to_existing_skills", [])
    }

    for candidate in candidates:
        decision = decisions.get(candidate["training_id"])
        if not decision:
            continue

        recommendation = {
            **candidate,
            "reason": decision["reason"] or candidate["reason"],
        }
        if candidate["training_id"] in locally_skipped_ids or decision["decision"] == "skip":
            skipped_due_to_existing_skills.append(
                {
                    **recommendation,
                    "priority": "niedrig",
                    "reason": candidate["reason"] if candidate["training_id"] in locally_skipped_ids else decision["reason"] or (
                        "Vom KI-Agenten nicht erneut empfohlen, weil vorhandene Fähigkeiten den Lernbedarf bereits abdecken."
                    ),
                }
            )
            continue

        if recommendation["booking_status"] != "available":
            purchase_recommendations.append(recommendation)
        else:
            optional_trainings.append(recommendation)

    return {
        "mandatory_trainings": [],
        "optional_trainings": _deduplicate_by_training_id(optional_trainings),
        "purchase_recommendations": _deduplicate_by_training_id(purchase_recommendations),
        "missing_competencies": candidate_matches["missing_competencies"],
        "skipped_due_to_existing_skills": _deduplicate_by_training_id(skipped_due_to_existing_skills),
    }


def _build_recommendation(training: Dict[str, Any], competency: Dict[str, Any], role_profile: Dict[str, Any]) -> Dict[str, Any]:
    booking_status = training.get("booking_status", "available")
    reason = (
        f"Empfohlen, weil die Rolle {role_profile['name']} die Kompetenz "
        f"{competency['name']} benoetigt."
    )
    if booking_status == "not_purchased":
        reason = (
            f"Kaufempfehlung: Die Schulung deckt die fuer {role_profile['name']} relevante Kompetenz "
            f"{competency['name']} ab, ist aber aktuell noch nicht im gebuchten Cornerstone-Angebot enthalten."
        )
    elif booking_status != "available":
        reason = (
            f"Pruefempfehlung: Die Schulung deckt die fuer {role_profile['name']} relevante Kompetenz "
            f"{competency['name']} ab, ist aber aktuell nicht verfuegbar und sollte durch HR geprueft werden."
        )

    return {
        "training_id": training["id"],
        "title": training["title"],
        "provider": training["provider"],
        "duration_minutes": training["duration_minutes"],
        "description": training["description"],
        "booking_status": booking_status,
        "cornerstone_status": booking_status,
        "priority": "mittel",
        "competency": {
            "id": competency["id"],
            "name": competency["name"],
        },
        "reason": reason,
        "source": training.get("source", "Mock-Cornerstone"),
    }


def _deduplicate_by_training_id(recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    unique: Dict[int, Dict[str, Any]] = {}
    for recommendation in recommendations:
        unique.setdefault(recommendation["training_id"], recommendation)
    return list(unique.values())


def _skill_text_covers_recommendation(
    current_skills: str,
    competency: Dict[str, Any],
    training: Dict[str, Any],
) -> bool:
    skill_text = _positive_skill_text(current_skills)
    if not skill_text:
        return False

    haystack = _normalize(
        " ".join(
            [
                competency["name"],
                competency.get("description", ""),
                training["title"],
                training.get("description", ""),
            ]
        )
    )
    relevant_tokens = _meaningful_tokens(haystack)
    skill_token_list = _tokens(skill_text)
    skill_tokens = {
        token
        for token in skill_token_list
        if token not in POSITIVE_SKILL_TERMS
        and token not in NEGATIVE_SKILL_TERMS
        and token not in GENERIC_SKILL_TOKENS
    }
    matched_pairs = _matched_skill_pairs(relevant_tokens, skill_tokens)
    if not matched_pairs:
        return False

    specific_match = any(relevant_token not in GENERIC_SKILL_TOKENS for relevant_token, _ in matched_pairs)
    has_positive_level_near_match = any(
        _has_positive_skill_signal_near_token(skill_token_list, skill_token)
        for _, skill_token in matched_pairs
    )
    return has_positive_level_near_match and specific_match


def _positive_skill_text(value: str) -> str:
    normalized = _normalize(value)
    marker = "kompetenzlucken"
    if marker in normalized:
        return normalized.split(marker, 1)[0]
    return normalized


def _matched_skill_pairs(relevant_tokens: Set[str], skill_tokens: Set[str]) -> List[tuple]:
    pairs = []
    for relevant_token in relevant_tokens:
        for skill_token in skill_tokens:
            if relevant_token == skill_token or relevant_token in skill_token or skill_token in relevant_token:
                pairs.append((relevant_token, skill_token))
    return pairs


def _has_positive_skill_signal_near_token(tokens: List[str], matched_token: str) -> bool:
    for index, token in enumerate(tokens):
        if token != matched_token:
            continue
        window = set(tokens[max(0, index - 4): index + 5])
        if window.intersection(NEGATIVE_SKILL_TERMS):
            return False
        if window.intersection(POSITIVE_SKILL_TERMS):
            return True
    return False


def _meaningful_tokens(value: str) -> Set[str]:
    return {
        token
        for token in _tokens(value)
        if len(token) > 2
        and token not in GENERIC_SKILL_TOKENS
        and token not in POSITIVE_SKILL_TERMS
        and token not in NEGATIVE_SKILL_TERMS
    }


def _tokens(value: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", value)


def _normalize(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "").encode("ascii", "ignore").decode("ascii")
    return normalized.lower().replace("ue", "u").replace("ae", "a").replace("oe", "o")
