from typing import Any, Dict, List, Optional

from learning_db import get_connection, rows_to_dicts


def search_cornerstone_trainings(competencies: List[Dict[str, Any]], role: Dict[str, Any]) -> List[Dict[str, Any]]:
    competency_ids = [item["id"] for item in competencies]
    if not competency_ids:
        return []

    placeholders = ",".join("?" for _ in competency_ids)
    with get_connection() as conn:
        rows = conn.execute(
            f"""
            SELECT DISTINCT
                t.*,
                c.id AS competency_id,
                c.name AS competency_name
            FROM trainings t
            JOIN competency_training_map ctm ON ctm.training_id = t.id
            JOIN competencies c ON c.id = ctm.competency_id
            WHERE c.id IN ({placeholders})
              AND t.booking_status != 'archived'
            ORDER BY t.title
            """,
            competency_ids,
        ).fetchall()

    trainings = rows_to_dicts(rows)
    for training in trainings:
        training["source"] = training.get("source") or "Mock-Cornerstone"
        training["role_context"] = role["name"]
    return trainings


def get_training_details(training_id: int) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM trainings WHERE id = ?", (training_id,)).fetchone()
        return dict(row) if row else None


def get_employee_transcript(employee_id: int) -> Dict[str, Any]:
    return {
        "employee_id": employee_id,
        "completed_training_ids": [],
        "source": "cornerstone_mock",
    }
