from fastapi import APIRouter, HTTPException

from app.core.config import get_settings
from app.core.store import store
from app.schemas.planning import AdvisingPlanResponse, PlanningRequest
from app.services.advising_service import AdvisingService
from app.services.catalog_service import CatalogService
from app.services.planner import PlannerService
from app.services.retrieval import RetrievalService


router = APIRouter(prefix="/plans", tags=["plans"])
catalog_service = CatalogService()
planner_service = PlannerService(catalog_service)
retrieval_service = RetrievalService(catalog_service)
advising_service = AdvisingService(planner_service, retrieval_service)


@router.post("/generate", response_model=AdvisingPlanResponse)
def generate_plan(request: PlanningRequest) -> AdvisingPlanResponse:
    transcript = store.transcripts.get(request.transcript_id)
    if transcript is None:
        raise HTTPException(status_code=404, detail="Transcript not found.")

    try:
        response = advising_service.generate_advising_plan(transcript, request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    settings = get_settings()
    store.plans[response.plan_id] = advising_service.to_entity(
        student_id=settings.default_student_id,
        transcript_id=request.transcript_id,
        response=response,
    )
    return response


@router.get("/{plan_id}", response_model=AdvisingPlanResponse)
def get_plan(plan_id: str) -> AdvisingPlanResponse:
    plan = store.plans.get(plan_id)
    if plan is None:
        raise HTTPException(status_code=404, detail="Plan not found.")
    return plan.response

