import os
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class LearningOnboardingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["LEARNING_ONBOARDING_DB_PATH"] = os.path.join(self.tmp.name, "test.sqlite3")
        os.environ["DISABLE_LLM_FOR_TESTS"] = "1"

        from learning_db import init_db

        init_db()

    def tearDown(self) -> None:
        self.tmp.cleanup()
        os.environ.pop("LEARNING_ONBOARDING_DB_PATH", None)
        os.environ.pop("DISABLE_LLM_FOR_TESTS", None)

    def test_seeded_roles_and_trainings_exist(self) -> None:
        from services.profile_service import list_roles
        from learning_db import get_connection

        roles = {role["name"] for role in list_roles()}
        self.assertEqual(
            {
                "Recruiter",
                "IT Support Specialist",
            },
            roles,
        )

        with get_connection() as conn:
            active = conn.execute(
                "SELECT booking_status FROM trainings WHERE booking_status != 'archived'"
            ).fetchall()
            total = conn.execute("SELECT COUNT(*) AS count FROM trainings").fetchone()["count"]
        self.assertEqual(10, total)
        self.assertEqual(10, len(active))
        self.assertTrue(all(row["booking_status"] in {"available", "not_purchased"} for row in active))

    def test_matching_uses_catalog_trainings_only(self) -> None:
        from learning_db import get_connection
        from services.learning_matcher import match_trainings
        from services.profile_service import load_role_profile

        profile = load_role_profile("Recruiter")
        matches = match_trainings(profile)
        recommended = matches["mandatory_trainings"] + matches["optional_trainings"]

        with get_connection() as conn:
            catalog_ids = {row["id"] for row in conn.execute("SELECT id FROM trainings").fetchall()}

        self.assertTrue(recommended)
        self.assertTrue(all(item["training_id"] in catalog_ids for item in recommended))
        self.assertTrue(all(item["reason"] for item in recommended))
        self.assertTrue(all("training_type" not in item for item in recommended))
        self.assertTrue(all("is_mandatory" not in item for item in recommended))

    def test_matching_skips_recruiter_training_when_skill_exists(self) -> None:
        from services.learning_matcher import match_trainings
        from services.profile_service import load_role_profile

        profile = load_role_profile("Recruiter")
        matches = match_trainings(
            profile,
            "Vorhandene Fähigkeiten: Bewerberkommunikation sicher vorhanden. Kompetenzlücken: kaum Erfahrung mit Interviews",
        )

        recommended_titles = {
            item["title"] for item in matches["mandatory_trainings"] + matches["optional_trainings"]
        }
        skipped_titles = {item["title"] for item in matches["skipped_due_to_existing_skills"]}

        self.assertNotIn("Bewerberkommunikation Basics", recommended_titles)
        self.assertIn("Bewerberkommunikation Basics", skipped_titles)
        self.assertIn("Interviewfuehrung Grundlagen", recommended_titles)

    def test_matching_does_not_treat_positive_words_as_skill_match(self) -> None:
        from services.learning_matcher import match_trainings
        from services.profile_service import load_role_profile

        profile = load_role_profile("Recruiter")
        matches = match_trainings(
            profile,
            "Vorhandene Fähigkeiten: Bewerberkommunikation ist sicher vorhanden. Kompetenzlücken: kaum Erfahrung mit Bewerberdaten",
        )

        recommended_titles = {
            item["title"] for item in matches["mandatory_trainings"] + matches["optional_trainings"]
        }
        skipped_titles = {item["title"] for item in matches["skipped_due_to_existing_skills"]}

        self.assertIn("Bewerberdaten sicher bearbeiten", recommended_titles)
        self.assertNotIn("Bewerberdaten sicher bearbeiten", skipped_titles)

    def test_matching_does_not_match_sicher_to_it_security(self) -> None:
        from services.learning_matcher import match_trainings
        from services.profile_service import load_role_profile

        profile = load_role_profile("IT Support Specialist")
        matches = match_trainings(
            profile,
            "Vorhandene Fähigkeiten: Tickets aufnehmen ist sicher vorhanden. Kompetenzlücken: Fehleranalyse",
        )

        skipped_titles = {item["title"] for item in matches["skipped_due_to_existing_skills"]}

        self.assertIn("Tickets bearbeiten Grundlagen", skipped_titles)
        self.assertNotIn("IT-Sicherheit fuer Support-Teams", skipped_titles)

    def test_llm_decision_cannot_override_existing_skill_skip(self) -> None:
        from services.learning_matcher import _apply_llm_decisions

        communication = {
            "training_id": 320,
            "title": "Bewerberkommunikation Basics",
            "description": "Grundlagen klarer Bewerberkommunikation.",
            "booking_status": "available",
            "priority": "niedrig",
            "competency": {"id": 2, "name": "Bewerber gut ansprechen"},
            "reason": "Nicht erneut empfohlen: Bewerberkommunikation vorhanden.",
        }
        result = _apply_llm_decisions(
            {
                "mandatory_trainings": [],
                "optional_trainings": [],
                "purchase_recommendations": [],
                "missing_competencies": [],
                "skipped_due_to_existing_skills": [communication],
            },
            [communication],
            {320: {"decision": "recommend", "reason": "LLM wuerde empfehlen."}},
        )

        self.assertFalse(result["mandatory_trainings"])
        self.assertEqual(["Bewerberkommunikation Basics"], [item["title"] for item in result["skipped_due_to_existing_skills"]])

    def test_generate_plan_has_review_and_four_weeks(self) -> None:
        from recommendation_agents import CoordinatorAgent

        plan = CoordinatorAgent().generate_onboarding_plan(
            {
                "first_name": "Max",
                "last_name": "Muster",
                "department": "IT",
                "role": "IT Support Specialist",
                "employment_type": "Vollzeit",
                "working_model": "Hybrid",
                "start_date": "2026-07-01",
                "manager": "Anna Beispiel",
            }
        )

        self.assertIsNotNone(plan["plan_id"])
        self.assertEqual(plan["review"]["manual_hr_review_required"], True)
        self.assertEqual({1, 2, 3, 4}, {task["week"] for task in plan["four_week_plan"]})
        self.assertIn("mandatory_trainings", plan)
        self.assertIn("optional_trainings", plan)
        self.assertIn("purchase_recommendations", plan)
        self.assertTrue(plan["purchase_recommendations"])
        self.assertTrue(
            all(item["booking_status"] != "available" for item in plan["purchase_recommendations"])
        )
        self.assertTrue(
            all(
                item["booking_status"] == "available"
                for item in plan["mandatory_trainings"] + plan["optional_trainings"]
            )
        )
        self.assertFalse(plan["mandatory_trainings"])
        self.assertTrue(all(not task["title"].startswith("Pflichtschulung") for task in plan["four_week_plan"]))

    def test_review_marks_are_grouped_by_training_with_employees(self) -> None:
        from learning_db import (
            get_training_by_title,
            insert_employee,
            list_training_review_marks,
            mark_training_for_review,
            get_connection,
        )

        employee_id = insert_employee(
            {
                "first_name": "Mila",
                "last_name": "Review",
                "department": "IT",
                "role": "Recruiter",
                "employment_type": "Vollzeit",
                "working_model": "Hybrid",
                "start_date": "2026-07-01",
                "manager": "Anna Beispiel",
            }
        )
        with get_connection() as conn:
            training_id = get_training_by_title(conn, "IT-Fehleranalyse Praxis")["id"]

        mark_training_for_review(training_id, "Bitte Einkauf pruefen.", employee_id)
        mark_training_for_review(training_id, "Bitte Einkauf erneut pruefen.", employee_id)
        groups = list_training_review_marks()

        self.assertEqual(1, len(groups))
        self.assertEqual("IT-Fehleranalyse Praxis", groups[0]["title"])
        self.assertEqual(1, len(groups[0]["marks"]))
        self.assertEqual("Mila Review", groups[0]["marks"][0]["employee_name"])
        self.assertEqual("Bitte Einkauf erneut pruefen.", groups[0]["marks"][0]["note"])

    def test_review_flags_missing_catalog_training_for_hr_review(self) -> None:
        from services.review_service import review_plan

        review = review_plan(
            {
                "required_competencies": [
                    {
                        "id": 999,
                        "name": "Beispielkompetenz ohne Kurs",
                        "description": "Nur fuer den Review-Test.",
                        "category": "Test",
                    }
                ],
                "mandatory_trainings": [],
                "optional_trainings": [],
                "missing_competencies": [
                    {
                        "id": 999,
                        "name": "Beispielkompetenz ohne Kurs",
                        "description": "Nur fuer den Review-Test.",
                        "category": "Test",
                    }
                ],
                "skipped_due_to_existing_skills": [],
                "four_week_plan": [{"title": "HR-Review und finale Entscheidung"}],
            }
        )

        self.assertIn(
            "Für die Kompetenz 'Beispielkompetenz ohne Kurs' wurde keine passende Schulung im Katalog gefunden. Eine manuelle Prüfung durch HR ist erforderlich.",
            review["warnings"],
        )

    def test_review_checks_entered_competency_gaps_against_catalog(self) -> None:
        from services.review_service import review_plan

        review = review_plan(
            {
                "employee": {"competency_gaps": "Fehleranalyse und Excel"},
                "required_competencies": [],
                "mandatory_trainings": [],
                "optional_trainings": [],
                "missing_competencies": [],
                "skipped_due_to_existing_skills": [],
                "four_week_plan": [{"title": "HR-Review und finale Entscheidung"}],
            }
        )

        self.assertIn(
            "Für die eingegebene Kompetenzlücke 'Excel' wurde keine passende Schulung im Katalog gefunden. Eine manuelle Prüfung durch HR ist erforderlich.",
            review["warnings"],
        )
        self.assertFalse(any("Fehleranalyse" in warning for warning in review["warnings"]))

if __name__ == "__main__":
    unittest.main()
