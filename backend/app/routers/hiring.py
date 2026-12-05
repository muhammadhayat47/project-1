"""Predictive Hiring Analytics endpoints."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.schemas import HiringForecastOut
from app.services.forecasting_service import forecast_hiring
from app.utils.taxonomy import JOB_TITLES

router = APIRouter(prefix="/api/hiring", tags=["hiring"])


@router.get("/forecast", response_model=HiringForecastOut)
def get_forecast(
    role: str = Query(default="Software Engineer"),
    location: str = Query(default="Global"),
    horizon: int = Query(default=6, ge=1, le=12),
    db: Session = Depends(get_db),
):
    """Hiring trend from real job postings recorded in the database (see posting_log)."""
    return forecast_hiring(role=role, location=location, horizon=horizon, db=db)


@router.get("/roles")
def list_roles():
    return {"roles": JOB_TITLES}
