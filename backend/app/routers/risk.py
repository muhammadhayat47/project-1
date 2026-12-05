"""AI Job Risk Assessment endpoints."""
from fastapi import APIRouter

from app.models.schemas import RiskOut, RiskRequest
from app.services.bls_projections import official_outlook
from app.services.risk_service import get_risk_model

router = APIRouter(prefix="/api/risk", tags=["risk"])


@router.post("/assess", response_model=RiskOut)
def assess(payload: RiskRequest):
    model = get_risk_model()
    result = model.predict(payload.job_title, payload.job_description)
    # Real, official counterpart to the model's estimate: what BLS projects for this kind of job.
    result["official_outlook"] = official_outlook(payload.job_title)
    return result
