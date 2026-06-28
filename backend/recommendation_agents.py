from typing import Any, Dict, List

from learning_db import insert_employee, save_generated_plan, update_plan_json
from services.audit_log_service import log_agent_action
from services.learning_matcher import match_trainings
from services.onboarding_plan_service import build_four_week_plan
from services.profile_service import load_role_profile
from services.review_service import review_plan


class RoleProfileAgent:
    name = "RoleProfileAgent"

    def run(self, role_name: str) -> Dict[str, Any]:
        profile = load_role_profile(role_name)
        log_agent_action(
            self.name,
            "load_role_profile",
            f"Rollenprofil fuer {role_name} aus der lokalen Datenbank geladen.",
            {"role_id": profile["id"], "competencies": len(profile["competencies"])},
        )
        return profile


class LearningMatchingAgent:
    name = "LearningMatchingAgent"

    def run(self, role_profile: Dict[str, Any], current_skills: str = "") -> Dict[str, Any]:
        matches = match_trainings(role_profile, current_skills)
        log_agent_action(
            self.name,
            "match_trainings",
            "Schulungen wurden aus dem simulierten Cornerstone-Katalog gematcht und mit vorhandenen Skills abgeglichen.",
            {
                "recommended": len(matches["mandatory_trainings"] + matches["optional_trainings"]),
                "purchase_recommendations": len(matches["purchase_recommendations"]),
                "missing_competencies": len(matches["missing_competencies"]),
                "skipped_due_to_existing_skills": len(matches.get("skipped_due_to_existing_skills", [])),
            },
        )
        return matches


class OnboardingPlanAgent:
    name = "OnboardingPlanAgent"

    def run(self, employee: Dict[str, Any], role_profile: Dict[str, Any], matches: Dict[str, Any]) -> List[Dict[str, Any]]:
        plan = build_four_week_plan(employee, role_profile, matches)
        log_agent_action(
            self.name,
            "build_four_week_plan",
            "Vier-Wochen-Plan mit empfohlenen Schulungen und HR-Review erstellt.",
            {"tasks": len(plan)},
        )
        return plan


class ReviewAgent:
    name = "ReviewAgent"

    def run(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        review = review_plan(plan)
        log_agent_action(
            self.name,
            "review_plan",
            "Plan auf Kompetenzluecken ohne passende Katalogschulung, Katalogbindung, Begruendungen, Datenschutz und HR-Entscheidungsvorbehalt geprueft.",
            {"status": review["status"], "warnings": review["warnings"]},
        )
        return review


class CoordinatorAgent:
    name = "CoordinatorAgent"

    def __init__(self) -> None:
        self.role_profile_agent = RoleProfileAgent()
        self.learning_matching_agent = LearningMatchingAgent()
        self.onboarding_plan_agent = OnboardingPlanAgent()
        self.review_agent = ReviewAgent()

    def generate_onboarding_plan(self, employee_payload: Dict[str, Any]) -> Dict[str, Any]:
        employee_id = insert_employee(employee_payload)
        role_profile = self.role_profile_agent.run(employee_payload["role"])
        skill_context = _build_skill_context(
            employee_payload.get("current_skills", ""),
            employee_payload.get("competency_gaps", ""),
        )
        matches = self.learning_matching_agent.run(role_profile, skill_context)
        four_week_plan = self.onboarding_plan_agent.run(employee_payload, role_profile, matches)
        recommended_week_by_training = {
            task["training_id"]: task["week"]
            for task in four_week_plan
            if task.get("training_id")
        }
        for recommendation in matches["mandatory_trainings"] + matches["optional_trainings"]:
            recommendation["recommended_week"] = recommended_week_by_training.get(recommendation["training_id"])

        plan = {
            "plan_id": None,
            "employee": {**employee_payload, "id": employee_id},
            "role_profile": {
                "id": role_profile["id"],
                "name": role_profile["name"],
                "department": role_profile["department"],
                "description": role_profile["description"],
            },
            "required_competencies": role_profile["competencies"],
            "mandatory_trainings": matches["mandatory_trainings"],
            "optional_trainings": matches["optional_trainings"],
            "purchase_recommendations": matches["purchase_recommendations"],
            "missing_competencies": matches["missing_competencies"],
            "skipped_due_to_existing_skills": matches.get("skipped_due_to_existing_skills", []),
            "four_week_plan": four_week_plan,
            "review": {},
            "manual_hr_review_required": True,
        }
        review = self.review_agent.run(plan)
        plan["review"] = review
        plan["manual_hr_review_required"] = review["manual_hr_review_required"]
        plan["document"] = _build_plan_document(plan)

        plan_id = save_generated_plan(employee_id, role_profile["id"], plan)
        plan["plan_id"] = plan_id
        update_plan_json(plan_id, plan)
        log_agent_action(
            self.name,
            "generate_onboarding_plan",
            "Gesamtprozess koordiniert und Plan persistiert.",
            {"plan_id": plan_id, "employee_id": employee_id, "role_id": role_profile["id"]},
            plan_id=plan_id,
        )
        return plan


def _build_skill_context(current_skills: str, competency_gaps: str) -> str:
    parts = []
    if current_skills.strip():
        parts.append(f"Vorhandene Fähigkeiten: {current_skills.strip()}")
    if competency_gaps.strip():
        parts.append(f"Kompetenzlücken: kaum Erfahrung mit {competency_gaps.strip()}")
    return ". ".join(parts)


def _build_plan_document(plan: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "title": f"HR-Onboarding- und Weiterbildungsplan: {plan['employee']['first_name']} {plan['employee']['last_name']}",
        "summary": (
            f"Rollenbasierter Vorschlag fuer {plan['role_profile']['name']}. "
            "Die finale Entscheidung verbleibt beim HR-Mitarbeitenden."
        ),
            "sections": [
                "Mitarbeiterdaten",
                "Rollen- und Kompetenzprofil",
                "Empfohlene Schulungen",
                "Vier-Wochen-Onboarding-Plan",
                "Review und Governance-Hinweise",
            ],
    }
