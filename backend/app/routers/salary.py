"""Global Salary Mapping endpoints."""
from fastapi import APIRouter, Query

from app.models.schemas import SalaryMapOut, SalaryTrendOut
from app.services.salary_service import get_salary_map, get_salary_trend

router = APIRouter(prefix="/api/salary", tags=["salary"])


@router.get("/map", response_model=SalaryMapOut)
def salary_map(
    role: str = Query(default="Software Engineer"),
    years_ahead: int = Query(default=0, ge=0, le=10, description="Project salaries this many years into the future (0 = today)."),
):
    return get_salary_map(role, years_ahead=years_ahead)


@router.get("/trend", response_model=SalaryTrendOut)
def salary_trend(
    role: str = Query(default="Software Engineer"),
    country_code: str | None = Query(default=None, description="ISO country code; omit for the global median."),
):
    return get_salary_trend(role, country_code)
