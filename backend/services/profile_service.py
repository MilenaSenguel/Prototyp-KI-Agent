from typing import Any, Dict, List

from learning_db import ROLES, get_connection, get_role_by_id, get_role_by_name, rows_to_dicts


def list_roles() -> List[Dict[str, Any]]:
    active_role_names = [role[0] for role in ROLES]
    placeholders = ",".join("?" for _ in active_role_names)
    with get_connection() as conn:
        return rows_to_dicts(
            conn.execute(
                f"SELECT * FROM roles WHERE name IN ({placeholders}) ORDER BY name",
                active_role_names,
            ).fetchall()
        )


def load_role_profile(role_name: str) -> Dict[str, Any]:
    with get_connection() as conn:
        role = dict(get_role_by_name(conn, role_name))
        competencies = rows_to_dicts(
            conn.execute(
                """
                SELECT c.*
                FROM role_competencies rc
                JOIN competencies c ON c.id = rc.competency_id
                WHERE rc.role_id = ?
                ORDER BY c.name
                """,
                (role["id"],),
            ).fetchall()
        )
    role["competencies"] = competencies
    return role


def load_role_profile_by_id(role_id: int) -> Dict[str, Any]:
    with get_connection() as conn:
        role = dict(get_role_by_id(conn, role_id))
    return load_role_profile(role["name"])
