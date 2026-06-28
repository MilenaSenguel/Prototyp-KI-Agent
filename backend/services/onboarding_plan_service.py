from datetime import datetime, timedelta
from typing import Any, Dict, List


def build_four_week_plan(employee: Dict[str, Any], role_profile: Dict[str, Any], matches: Dict[str, Any]) -> List[Dict[str, Any]]:
    start = datetime.strptime(employee["start_date"], "%Y-%m-%d")
    tasks: List[Dict[str, Any]] = [
        {
            "week": 1,
            "date": start.strftime("%Y-%m-%d"),
            "title": "HR-Onboarding und Rollenueberblick",
            "description": f"HR prueft den Onboarding-Plan fuer {role_profile['name']} und bespricht Ziele, Rolle und Governance-Hinweise.",
            "owner": "HR",
        },
        {
            "week": 1,
            "date": (start + timedelta(days=1)).strftime("%Y-%m-%d"),
            "title": "Manager-Abstimmung",
            "description": f"{employee['manager']} validiert Prioritaeten und finale Schulungsauswahl.",
            "owner": "Manager",
        },
    ]

    for index, training in enumerate(matches["mandatory_trainings"] + matches["optional_trainings"]):
        week = min(4, 1 + index // 2)
        tasks.append(_training_task(start, week, training))

    tasks.append(
        {
            "week": 4,
            "date": (start + timedelta(days=24)).strftime("%Y-%m-%d"),
            "title": "HR-Review und finale Entscheidung",
            "description": "HR prueft Empfehlungen, passt den Plan bei Bedarf an und entscheidet final ueber die Umsetzung.",
            "owner": "HR",
        }
    )
    _ensure_week_coverage(tasks, start)
    return sorted(tasks, key=lambda item: (item["week"], item["date"], item["title"]))


def _training_task(start: datetime, week: int, training: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "week": week,
        "date": (start + timedelta(days=(week - 1) * 7 + 2)).strftime("%Y-%m-%d"),
        "title": f"Schulung: {training['title']}",
        "description": training["reason"],
        "owner": "Mitarbeitender / HR",
        "training_id": training["training_id"],
    }


def _ensure_week_coverage(tasks: List[Dict[str, Any]], start: datetime) -> None:
    existing_weeks = {task["week"] for task in tasks}
    for week in range(1, 5):
        if week in existing_weeks:
            continue
        tasks.append(
            {
                "week": week,
                "date": (start + timedelta(days=(week - 1) * 7 + 3)).strftime("%Y-%m-%d"),
                "title": f"Woche {week}: Fortschrittscheck",
                "description": "HR und Fuehrungskraft pruefen Fortschritt, offene Fragen und ob weitere Lernmassnahmen noetig sind.",
                "owner": "HR / Manager",
            }
        )
