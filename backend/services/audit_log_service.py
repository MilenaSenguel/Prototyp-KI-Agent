import json
from typing import Any, Dict, Optional

from learning_db import get_connection


def log_agent_action(
    agent_name: str,
    action: str,
    rationale: str,
    metadata: Optional[Dict[str, Any]] = None,
    plan_id: Optional[int] = None,
) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO agent_audit_logs (plan_id, agent_name, action, rationale, metadata_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                plan_id,
                agent_name,
                action,
                rationale,
                json.dumps(metadata or {}, ensure_ascii=False),
            ),
        )
