import json
import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "learning_onboarding.sqlite3"


ROLES = [
    ("Recruiter", "Personalmanagement", "Rolle fuer Bewerberkontakt, Interviews und Abstimmung mit Fachabteilungen."),
    ("IT Support Specialist", "IT", "Rolle fuer Anwendersupport, einfache Fehleranalyse und nachvollziehbare Loesungen."),
]


COMPETENCIES = [
    ("Bewerber gut ansprechen", "Freundlich und klar mit Bewerbenden kommunizieren.", "Recruiting"),
    ("Interviews vorbereiten und fuehren", "Gespraeche strukturieren, Fragen vorbereiten und Antworten einordnen.", "Recruiting"),
    ("Bewerberdaten sorgfaeltig behandeln", "Persoenliche Daten im Recruiting ordentlich und vertraulich bearbeiten.", "Recruiting"),
    ("Zusammenarbeit mit Fachbereichen", "Anforderungen mit Fachabteilungen klaeren und Rueckmeldungen abstimmen.", "Recruiting"),
    ("Stellenanzeigen verstehen", "Anforderungen einer Stelle aufnehmen und verstaendlich beschreiben.", "Recruiting"),
    ("Tickets aufnehmen und bearbeiten", "Supportanfragen erfassen, priorisieren und nachvollziehbar loesen.", "IT"),
    ("Anwender freundlich unterstuetzen", "Technische Hilfe verstaendlich erklaeren und ruhig kommunizieren.", "IT"),
    ("Einfache Fehleranalyse", "Typische Arbeitsplatzprobleme Schritt fuer Schritt eingrenzen.", "IT"),
    ("IT-Sicherheit im Alltag", "Sicher mit Passwoertern, Zugriffen und verdaechtigen Nachrichten umgehen.", "IT"),
    ("Loesungen dokumentieren", "Geloeste Probleme so dokumentieren, dass andere sie wiederverwenden koennen.", "IT"),
]


TRAININGS = [
    ("Bewerberkommunikation Basics", "Cornerstone Mock", 90, "E-Learning", False, "Einfacher Einstieg in klare, freundliche und verbindliche Kommunikation mit Bewerbenden.", "available"),
    ("Interviewfuehrung Grundlagen", "Cornerstone Mock", 120, "Workshop", False, "Interviews vorbereiten, passende Fragen stellen und Antworten strukturiert bewerten.", "available"),
    ("Bewerberdaten sicher bearbeiten", "Cornerstone Mock", 75, "E-Learning", False, "Grundlagen zum sorgfaeltigen Umgang mit Bewerberdaten, Notizen und Weitergaben im Recruiting.", "available"),
    ("Tickets bearbeiten Grundlagen", "Cornerstone Mock", 90, "E-Learning", False, "Support-Tickets sauber aufnehmen, priorisieren, bearbeiten und den Status nachvollziehbar halten.", "available"),
    ("Freundliche IT-Support-Kommunikation", "Cornerstone Mock", 120, "Workshop", False, "Technische Probleme ruhig erklaeren, Rueckfragen stellen und Anwender verstaendlich begleiten.", "available"),
    ("Stellenanzeigen klar formulieren", "Cornerstone Mock", 120, "Workshop", False, "Anforderungen aus Fachbereichen aufnehmen und daraus einfache, klare Stellenanzeigen formulieren.", "not_purchased"),
    ("Zusammenarbeit mit Fachabteilungen", "Cornerstone Mock", 120, "Workshop", False, "Erwartungen, Rueckmeldungen und Entscheidungen mit Fachabteilungen im Recruiting abstimmen.", "not_purchased"),
    ("IT-Fehleranalyse Praxis", "Cornerstone Mock", 150, "Workshop", False, "Typische Arbeitsplatzprobleme systematisch eingrenzen und einfache Loesungswege pruefen.", "not_purchased"),
    ("IT-Sicherheit fuer Support-Teams", "Cornerstone Mock", 90, "E-Learning", False, "Alltagsnahe Grundlagen zu Passwoertern, Zugriffen, Phishing und sicherem Supportverhalten.", "not_purchased"),
    ("Wissensdatenbank und Dokumentation", "Cornerstone Mock", 90, "E-Learning", False, "Geloeste Supportfaelle kurz, sauber und wiederverwendbar dokumentieren.", "not_purchased"),
]


ROLE_COMPETENCIES = {
    "Recruiter": [
        ("Bewerber gut ansprechen", "basic", False),
        ("Interviews vorbereiten und fuehren", "basic", False),
        ("Bewerberdaten sorgfaeltig behandeln", "basic", False),
        ("Zusammenarbeit mit Fachbereichen", "basic", False),
        ("Stellenanzeigen verstehen", "basic", False),
    ],
    "IT Support Specialist": [
        ("Tickets aufnehmen und bearbeiten", "basic", False),
        ("Anwender freundlich unterstuetzen", "basic", False),
        ("Einfache Fehleranalyse", "basic", False),
        ("IT-Sicherheit im Alltag", "basic", False),
        ("Loesungen dokumentieren", "basic", False),
    ],
}


COMPETENCY_TRAININGS = {
    "Bewerber gut ansprechen": ["Bewerberkommunikation Basics"],
    "Interviews vorbereiten und fuehren": ["Interviewfuehrung Grundlagen"],
    "Bewerberdaten sorgfaeltig behandeln": ["Bewerberdaten sicher bearbeiten"],
    "Zusammenarbeit mit Fachbereichen": ["Zusammenarbeit mit Fachabteilungen"],
    "Stellenanzeigen verstehen": ["Stellenanzeigen klar formulieren"],
    "Tickets aufnehmen und bearbeiten": ["Tickets bearbeiten Grundlagen"],
    "Anwender freundlich unterstuetzen": ["Freundliche IT-Support-Kommunikation"],
    "Einfache Fehleranalyse": ["IT-Fehleranalyse Praxis"],
    "IT-Sicherheit im Alltag": ["IT-Sicherheit fuer Support-Teams"],
    "Loesungen dokumentieren": ["Wissensdatenbank und Dokumentation"],
}


def db_path() -> Path:
    override = os.getenv("LEARNING_ONBOARDING_DB_PATH")
    return Path(override) if override else DEFAULT_DB_PATH


def get_connection() -> sqlite3.Connection:
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                department TEXT NOT NULL,
                role TEXT NOT NULL,
                employment_type TEXT NOT NULL,
                working_model TEXT NOT NULL,
                start_date TEXT NOT NULL,
                manager TEXT NOT NULL,
                job_title TEXT,
                onboarding_package TEXT,
                current_skills TEXT,
                competency_gaps TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS roles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                department TEXT NOT NULL,
                description TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS competencies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS role_competencies (
                role_id INTEGER NOT NULL,
                competency_id INTEGER NOT NULL,
                required_level TEXT NOT NULL,
                is_mandatory INTEGER NOT NULL,
                PRIMARY KEY (role_id, competency_id),
                FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE,
                FOREIGN KEY (competency_id) REFERENCES competencies(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS trainings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT UNIQUE NOT NULL,
                provider TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                training_type TEXT NOT NULL,
                is_mandatory INTEGER NOT NULL,
                description TEXT NOT NULL,
                booking_status TEXT NOT NULL DEFAULT 'available',
                source TEXT NOT NULL DEFAULT 'Mock-Cornerstone'
            );

            CREATE TABLE IF NOT EXISTS competency_training_map (
                competency_id INTEGER NOT NULL,
                training_id INTEGER NOT NULL,
                PRIMARY KEY (competency_id, training_id),
                FOREIGN KEY (competency_id) REFERENCES competencies(id) ON DELETE CASCADE,
                FOREIGN KEY (training_id) REFERENCES trainings(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS onboarding_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plan_id INTEGER,
                week INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                owner TEXT NOT NULL,
                training_id INTEGER,
                FOREIGN KEY (training_id) REFERENCES trainings(id)
            );

            CREATE TABLE IF NOT EXISTS generated_plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER NOT NULL,
                role_id INTEGER NOT NULL,
                plan_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees(id),
                FOREIGN KEY (role_id) REFERENCES roles(id)
            );

            CREATE TABLE IF NOT EXISTS agent_audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plan_id INTEGER,
                agent_name TEXT NOT NULL,
                action TEXT NOT NULL,
                rationale TEXT NOT NULL,
                metadata_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (plan_id) REFERENCES generated_plans(id)
            );

            CREATE TABLE IF NOT EXISTS learning_transcripts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER NOT NULL,
                training_id INTEGER NOT NULL,
                status TEXT NOT NULL,
                completion_date TEXT,
                note TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(employee_id, training_id),
                FOREIGN KEY (employee_id) REFERENCES employees(id),
                FOREIGN KEY (training_id) REFERENCES trainings(id)
            );

            CREATE TABLE IF NOT EXISTS training_review_marks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER,
                training_id INTEGER NOT NULL,
                note TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees(id),
                FOREIGN KEY (training_id) REFERENCES trainings(id)
            );
            """
        )
        migrate_schema(conn)
        seed_db(conn)


def migrate_schema(conn: sqlite3.Connection) -> None:
    _add_column(conn, "employees", "job_title", "TEXT")
    _add_column(conn, "employees", "onboarding_package", "TEXT")
    _add_column(conn, "employees", "current_skills", "TEXT")
    _add_column(conn, "employees", "competency_gaps", "TEXT")
    _add_column(conn, "trainings", "booking_status", "TEXT NOT NULL DEFAULT 'available'")
    _add_column(conn, "trainings", "source", "TEXT NOT NULL DEFAULT 'Mock-Cornerstone'")
    sync_reference_data(conn)


def sync_reference_data(conn: sqlite3.Connection) -> None:
    active_role_names = [role[0] for role in ROLES]
    if active_role_names:
        placeholders = ",".join("?" for _ in active_role_names)
        conn.execute(
            f"DELETE FROM role_competencies WHERE role_id IN (SELECT id FROM roles WHERE name NOT IN ({placeholders}))",
            active_role_names,
        )
    active_training_titles = [training[0] for training in TRAININGS]
    if active_training_titles:
        placeholders = ",".join("?" for _ in active_training_titles)
        conn.execute(
            f"UPDATE trainings SET booking_status = 'archived' WHERE title NOT IN ({placeholders})",
            active_training_titles,
        )
    for name, department, description in ROLES:
        conn.execute(
            """
            INSERT INTO roles (name, department, description)
            VALUES (?, ?, ?)
            ON CONFLICT(name) DO UPDATE SET
                department = excluded.department,
                description = excluded.description
            """,
            (name, department, description),
        )
    for name, description, category in COMPETENCIES:
        conn.execute(
            """
            INSERT INTO competencies (name, description, category)
            VALUES (?, ?, ?)
            ON CONFLICT(name) DO UPDATE SET
                description = excluded.description,
                category = excluded.category
            """,
            (name, description, category),
        )
    for title, provider, duration, kind, required, desc, status in TRAININGS:
        conn.execute(
            """
            INSERT INTO trainings (
                title, provider, duration_minutes, training_type, is_mandatory,
                description, booking_status, source
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 'Mock-Cornerstone')
            ON CONFLICT(title) DO UPDATE SET
                provider = excluded.provider,
                duration_minutes = excluded.duration_minutes,
                training_type = excluded.training_type,
                is_mandatory = excluded.is_mandatory,
                description = excluded.description,
                booking_status = excluded.booking_status,
                source = excluded.source
            """,
            (title, provider, duration, kind, int(required), desc, status),
        )
    for role_name, competencies in ROLE_COMPETENCIES.items():
        role_id = get_role_by_name(conn, role_name)["id"]
        conn.execute("DELETE FROM role_competencies WHERE role_id = ?", (role_id,))
        for competency_name, level, required in competencies:
            competency_id = get_competency_by_name(conn, competency_name)["id"]
            conn.execute(
                """
                INSERT INTO role_competencies (role_id, competency_id, required_level, is_mandatory)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(role_id, competency_id) DO UPDATE SET
                    required_level = excluded.required_level,
                    is_mandatory = excluded.is_mandatory
                """,
                (role_id, competency_id, level, int(required)),
            )
    for competency_name, training_titles in COMPETENCY_TRAININGS.items():
        competency_id = get_competency_by_name(conn, competency_name)["id"]
        for title in training_titles:
            training_id = get_training_by_title(conn, title)["id"]
            conn.execute(
                """
                INSERT INTO competency_training_map (competency_id, training_id)
                VALUES (?, ?)
                ON CONFLICT(competency_id, training_id) DO NOTHING
                """,
                (competency_id, training_id),
            )
    purge_archived_trainings(conn)


def purge_archived_trainings(conn: sqlite3.Connection) -> None:
    archived_ids = [
        row["id"]
        for row in conn.execute("SELECT id FROM trainings WHERE booking_status = 'archived'").fetchall()
    ]
    if not archived_ids:
        return

    placeholders = ",".join("?" for _ in archived_ids)
    conn.execute(f"DELETE FROM training_review_marks WHERE training_id IN ({placeholders})", archived_ids)
    conn.execute(f"DELETE FROM learning_transcripts WHERE training_id IN ({placeholders})", archived_ids)
    conn.execute(f"UPDATE onboarding_tasks SET training_id = NULL WHERE training_id IN ({placeholders})", archived_ids)
    conn.execute(f"DELETE FROM competency_training_map WHERE training_id IN ({placeholders})", archived_ids)
    conn.execute(f"DELETE FROM trainings WHERE id IN ({placeholders})", archived_ids)


def _add_column(conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
    columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in columns:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def seed_db(conn: sqlite3.Connection) -> None:
    if conn.execute("SELECT COUNT(*) AS count FROM roles").fetchone()["count"]:
        return
    sync_reference_data(conn)


def get_role_by_name(conn: sqlite3.Connection, role_name: str) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM roles WHERE lower(name) = lower(?)", (role_name,)).fetchone()
    if not row:
        raise ValueError(f"Rolle '{role_name}' wurde nicht gefunden")
    return row


def get_role_by_id(conn: sqlite3.Connection, role_id: int) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM roles WHERE id = ?", (role_id,)).fetchone()
    if not row:
        raise ValueError(f"Rolle mit ID {role_id} wurde nicht gefunden")
    return row


def get_competency_by_name(conn: sqlite3.Connection, name: str) -> sqlite3.Row:
    return conn.execute("SELECT * FROM competencies WHERE name = ?", (name,)).fetchone()


def get_training_by_title(conn: sqlite3.Connection, title: str) -> sqlite3.Row:
    return conn.execute("SELECT * FROM trainings WHERE title = ?", (title,)).fetchone()


def rows_to_dicts(rows: List[sqlite3.Row]) -> List[Dict[str, Any]]:
    return [dict(row) for row in rows]


def insert_employee(payload: Dict[str, Any]) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO employees (
                first_name, last_name, department, role, employment_type,
                working_model, start_date, manager, job_title, onboarding_package, current_skills, competency_gaps
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["first_name"],
                payload["last_name"],
                payload["department"],
                payload["role"],
                payload["employment_type"],
                payload["working_model"],
                payload["start_date"],
                payload["manager"],
                payload.get("job_title"),
                payload.get("onboarding_package"),
                payload.get("current_skills", ""),
                payload.get("competency_gaps", ""),
            ),
        )
        return int(cursor.lastrowid)


def save_generated_plan(employee_id: int, role_id: int, plan: Dict[str, Any]) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO generated_plans (employee_id, role_id, plan_json) VALUES (?, ?, ?)",
            (employee_id, role_id, json.dumps(plan, ensure_ascii=False)),
        )
        plan_id = int(cursor.lastrowid)
        for task in plan.get("four_week_plan", []):
            conn.execute(
                """
                INSERT INTO onboarding_tasks (plan_id, week, title, description, owner, training_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    plan_id,
                    task["week"],
                    task["title"],
                    task["description"],
                    task["owner"],
                    task.get("training_id"),
                ),
            )
        return plan_id


def update_plan_json(plan_id: int, plan: Dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE generated_plans SET plan_json = ? WHERE id = ?",
            (json.dumps(plan, ensure_ascii=False), plan_id),
        )


def get_plan(plan_id: int) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        row = conn.execute("SELECT plan_json FROM generated_plans WHERE id = ?", (plan_id,)).fetchone()
        return json.loads(row["plan_json"]) if row else None


def search_employees(query: str = "") -> List[Dict[str, Any]]:
    term = f"%{query.strip()}%"
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM employees
            WHERE ? = '%%'
               OR first_name || ' ' || last_name LIKE ?
               OR role LIKE ?
               OR department LIKE ?
            ORDER BY created_at DESC, id DESC
            """,
            (term, term, term, term),
        ).fetchall()
        return rows_to_dicts(rows)


def get_employee(employee_id: int) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM employees WHERE id = ?", (employee_id,)).fetchone()
        return dict(row) if row else None


def get_learning_transcript(employee_id: int) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                lt.training_id,
                lt.status,
                lt.completion_date,
                lt.note,
                t.title,
                t.description,
                t.duration_minutes,
                t.booking_status,
                t.source
            FROM learning_transcripts lt
            JOIN trainings t ON t.id = lt.training_id
            WHERE lt.employee_id = ?
            ORDER BY lt.created_at DESC
            """,
            (employee_id,),
        ).fetchall()
        return rows_to_dicts(rows)


def upsert_training_status(employee_id: int, training_id: int, status: str, note: str = "") -> Dict[str, Any]:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO learning_transcripts (employee_id, training_id, status, note)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(employee_id, training_id) DO UPDATE SET
                status = excluded.status,
                note = excluded.note
            """,
            (employee_id, training_id, status, note),
        )
    return {"employee_id": employee_id, "training_id": training_id, "status": status, "note": note}


def mark_training_for_review(training_id: int, note: str, employee_id: Optional[int] = None) -> Dict[str, Any]:
    with get_connection() as conn:
        if employee_id is not None:
            existing = conn.execute(
                "SELECT id FROM training_review_marks WHERE employee_id = ? AND training_id = ?",
                (employee_id, training_id),
            ).fetchone()
            if existing:
                conn.execute(
                    """
                    UPDATE training_review_marks
                    SET note = ?, created_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                    """,
                    (note, existing["id"]),
                )
                return {"employee_id": employee_id, "training_id": training_id, "status": "marked_for_review", "note": note}
        conn.execute(
            "INSERT INTO training_review_marks (employee_id, training_id, note) VALUES (?, ?, ?)",
            (employee_id, training_id, note),
        )
    return {"employee_id": employee_id, "training_id": training_id, "status": "marked_for_review", "note": note}


def list_training_review_marks() -> List[Dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                trm.id AS mark_id,
                trm.training_id,
                trm.employee_id,
                trm.note,
                trm.created_at,
                t.title AS training_title,
                t.description AS training_description,
                t.provider,
                t.duration_minutes,
                t.booking_status,
                t.source,
                e.first_name,
                e.last_name,
                e.department,
                e.role
            FROM training_review_marks trm
            JOIN trainings t ON t.id = trm.training_id
            LEFT JOIN employees e ON e.id = trm.employee_id
            ORDER BY trm.created_at DESC, trm.id DESC
            """
        ).fetchall()

    grouped: Dict[int, Dict[str, Any]] = {}
    seen_marks = set()
    for row in rows_to_dicts(rows):
        mark_key = (row["training_id"], row["employee_id"] or f"mark-{row['mark_id']}")
        if mark_key in seen_marks:
            continue
        seen_marks.add(mark_key)
        training = grouped.setdefault(
            row["training_id"],
            {
                "training_id": row["training_id"],
                "title": row["training_title"],
                "description": row["training_description"],
                "provider": row["provider"],
                "duration_minutes": row["duration_minutes"],
                "booking_status": row["booking_status"],
                "source": row["source"],
                "marks": [],
            },
        )
        training["marks"].append(
            {
                "mark_id": row["mark_id"],
                "employee_id": row["employee_id"],
                "employee_name": (
                    f"{row['first_name']} {row['last_name']}"
                    if row.get("first_name") and row.get("last_name")
                    else "Ohne Mitarbeitendenbezug"
                ),
                "department": row.get("department") or "-",
                "role": row.get("role") or "-",
                "note": row["note"],
                "created_at": row["created_at"],
            }
        )

    return list(grouped.values())


def find_trainings_for_competency_names(competency_names: List[str]) -> List[Dict[str, Any]]:
    if not competency_names:
        return []
    normalized = [item.strip().lower() for item in competency_names if item.strip()]
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT DISTINCT
                t.*,
                c.id AS competency_id,
                c.name AS competency_name,
                c.description AS competency_description
            FROM trainings t
            JOIN competency_training_map ctm ON ctm.training_id = t.id
            JOIN competencies c ON c.id = ctm.competency_id
            ORDER BY t.title
            """
        ).fetchall()
    candidates = rows_to_dicts(rows)
    matched = []
    for row in candidates:
        haystack = f"{row['competency_name']} {row['title']}".lower()
        if any(term in haystack or haystack in term for term in normalized):
            matched.append(row)
    return matched
