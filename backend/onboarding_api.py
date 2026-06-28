from typing import Any, Dict

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from learning_db import (
    get_connection,
    get_employee,
    get_learning_transcript,
    get_plan,
    init_db,
    list_training_review_marks,
    mark_training_for_review,
    rows_to_dicts,
    search_employees,
    upsert_training_status,
)
from recommendation_agents import CoordinatorAgent
from services.profile_service import list_roles, load_role_profile_by_id


app = FastAPI(title="Role-Based Learning Onboarding API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

coordinator = CoordinatorAgent()


class GeneratePlanRequest(BaseModel):
    first_name: str = Field(..., min_length=1)
    last_name: str = Field(..., min_length=1)
    department: str = Field(..., min_length=1)
    role: str = Field(..., min_length=1)
    employment_type: str = Field(..., min_length=1)
    working_model: str = Field(..., min_length=1)
    start_date: str = Field(..., min_length=10)
    manager: str = Field(..., min_length=1)
    job_title: str = ""
    onboarding_package: str = ""
    current_skills: str = ""
    competency_gaps: str = ""


class MarkReviewRequest(BaseModel):
    employee_id: int = 0
    note: str = "HR soll pruefen, ob diese Schulung gebucht werden sollte."


@app.on_event("startup")
async def startup() -> None:
    init_db()


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/onboarding-plan/generate")
async def generate_onboarding_plan(request: GeneratePlanRequest) -> Dict[str, Any]:
    try:
        return coordinator.generate_onboarding_plan(request.dict())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/roles")
async def get_roles() -> Dict[str, Any]:
    roles = list_roles()
    return {"total_roles": len(roles), "roles": roles}


@app.get("/roles/{role_id}/competency-profile")
async def get_role_competency_profile(role_id: int) -> Dict[str, Any]:
    try:
        return load_role_profile_by_id(role_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/trainings")
async def get_trainings() -> Dict[str, Any]:
    with get_connection() as conn:
        trainings = rows_to_dicts(
            conn.execute(
                """
                SELECT
                    id,
                    title,
                    provider,
                    duration_minutes,
                    description,
                    booking_status,
                    source
                FROM trainings
                WHERE booking_status != 'archived'
                ORDER BY title
                """
            ).fetchall()
        )
    return {"total_trainings": len(trainings), "trainings": trainings}


@app.get("/training-review-marks")
async def get_training_review_marks() -> Dict[str, Any]:
    review_marks = list_training_review_marks()
    return {
        "total_trainings": len(review_marks),
        "total_marks": sum(len(item["marks"]) for item in review_marks),
        "review_marks": review_marks,
    }


@app.get("/plans/{plan_id}")
async def get_generated_plan(plan_id: int) -> Dict[str, Any]:
    plan = get_plan(plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail=f"Plan {plan_id} wurde nicht gefunden")
    return plan


@app.get("/employees")
async def get_employees(query: str = Query("", alias="query")) -> Dict[str, Any]:
    employees = search_employees(query)
    return {"total_employees": len(employees), "employees": employees}


@app.get("/employees/{employee_id}")
async def get_employee_detail(employee_id: int) -> Dict[str, Any]:
    employee = get_employee(employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail=f"Mitarbeitender {employee_id} wurde nicht gefunden")
    return employee


@app.get("/employees/{employee_id}/learning-transcript")
async def get_employee_learning_transcript(employee_id: int) -> Dict[str, Any]:
    if not get_employee(employee_id):
        raise HTTPException(status_code=404, detail=f"Mitarbeitender {employee_id} wurde nicht gefunden")
    transcript = get_learning_transcript(employee_id)
    return {"employee_id": employee_id, "completed_trainings": transcript, "transcript": transcript}


@app.post("/employees/{employee_id}/trainings/{training_id}/invite")
async def invite_employee_to_training(employee_id: int, training_id: int) -> Dict[str, Any]:
    employee = get_employee(employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail=f"Mitarbeitender {employee_id} wurde nicht gefunden")
    with get_connection() as conn:
        training = conn.execute("SELECT * FROM trainings WHERE id = ?", (training_id,)).fetchone()
    if not training:
        raise HTTPException(status_code=404, detail=f"Training {training_id} wurde nicht gefunden")
    if training["booking_status"] != "available":
        raise HTTPException(status_code=400, detail="Training ist im Mock-Cornerstone-Angebot nicht verfuegbar")
    result = upsert_training_status(
        employee_id,
        training_id,
        "invited",
        "Einladung wurde simuliert versendet.",
    )
    return {**result, "message": "Einladung wurde simuliert versendet."}


@app.post("/trainings/{training_id}/mark-for-review")
async def mark_training_review(training_id: int, request: MarkReviewRequest) -> Dict[str, Any]:
    with get_connection() as conn:
        training = conn.execute("SELECT * FROM trainings WHERE id = ?", (training_id,)).fetchone()
    if not training:
        raise HTTPException(status_code=404, detail=f"Training {training_id} wurde nicht gefunden")
    employee_id = request.employee_id or None
    result = mark_training_for_review(training_id, request.note, employee_id)
    return {**result, "message": "Schulung wurde zur HR-Pruefung vorgemerkt."}


# Compatibility endpoint for existing role dropdown consumers.
@app.get("/role-templates")
async def get_role_templates() -> Dict[str, Any]:
    roles = list_roles()
    return {
        "total_roles": len(roles),
        "roles": [
            {
                "id": role["id"],
                "role_name": role["name"],
                "department": role["department"],
                "tasks": ["HR prueft den generierten Onboarding- und Weiterbildungsplan."],
                "devices": [],
                "skills": [],
            }
            for role in roles
        ],
    }
