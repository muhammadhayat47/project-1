"""Dashboard summary endpoint — aggregates a snapshot across modules for the home screen."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import db_models
from app.security import get_current_user_optional
from app.services import live_data
from app.services.data_provenance import summary as data_provenance_summary
from app.services.forecasting_service import forecast_hiring
from app.services.market_salary import market_salary_points
from app.services.salary_service import get_salary_map

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

# Roles tracked in the "market movers" list: a mix of fast-growing and cooling work.
MOVER_ROLES = [
    "AI Engineer", "Machine Learning Engineer", "Cloud Engineer", "Cybersecurity Analyst",
    "Data Scientist", "Software Engineer", "Customer Support Specialist", "Data Entry Clerk",
]


@router.get("/data-quality")
def data_quality():
    """How much of the data in the app is real, derived from real inputs, or an estimate: computed from the
    provenance register, so the numbers always match what the code actually does."""
    return data_provenance_summary()


@router.get("/market-pulse")
def market_pulse(
    role: str | None = Query(default=None, description="Role to focus on; defaults to your target role."),
    current_user: db_models.User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """A live snapshot of the job market for the dashboard: pay, hiring momentum
    and which roles are heating up or cooling down right now."""
    focus = (role or (current_user.target_role if current_user and current_user.target_role else None) or "Software Engineer").strip()

    salary = get_salary_map(focus)
    hiring = forecast_hiring(focus, "Global", horizon=3, db=db)

    movers = []
    for r in MOVER_ROLES:
        # Movers use the built-in market model only (use_live=False) so a dashboard
        # refresh never fans out into dozens of calls to the free live-data APIs.
        pts = market_salary_points(r, use_live=False)
        growth = sum(p["growth_pct_yearly"] for p in pts) / len(pts)
        median = sorted(p["median_salary_usd"] for p in pts)[len(pts) // 2]
        movers.append({
            "role": r,
            "growth_pct_yearly": round(growth, 1),
            "global_median_usd": median,
            "trend": "Rising" if growth >= 3.5 else "Cooling" if growth < 2 else "Stable",
        })
    movers.sort(key=lambda m: m["growth_pct_yearly"], reverse=True)

    return {
        "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "focus_role": focus,
        "last_live_refresh": live_data.last_refresh_iso(),
        "salary": {
            "global_median_usd": salary["global_median_usd"],
            "growth_pct_yearly": salary["avg_growth_pct_yearly"],
            "trend": salary["market_trend"],
            "data_source": salary["data_source"],
        },
        "hiring": {
            "momentum": hiring["hiring_momentum"],
            "monthly_growth_rate_pct": hiring["monthly_growth_rate_pct"],
            "month_to_date": hiring["month_to_date"],
            "data_source": hiring["data_source"],
            "has_real_data": hiring.get("has_real_data", False),
            "data_note": hiring.get("data_note"),
        },
        "movers": movers,
    }


@router.get("/summary")
def summary(
    current_user: db_models.User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    if not current_user:
        return {
            "signed_in": False,
            "resumes_uploaded": 0,
            "roadmaps_generated": 0,
            "applications_in_queue": 0,
            "applications_applied": 0,
            "latest_roadmap_role": None,
        }

    resumes = db.query(db_models.ResumeProfile).filter(db_models.ResumeProfile.owner_id == current_user.id).count()
    roadmaps = (
        db.query(db_models.SavedRoadmap)
        .filter(db_models.SavedRoadmap.owner_id == current_user.id)
        .order_by(db_models.SavedRoadmap.created_at.desc())
        .all()
    )
    applications = db.query(db_models.ApplicationLog).filter(db_models.ApplicationLog.owner_id == current_user.id).all()
    applied_count = sum(1 for a in applications if a.status == "applied")
    # "In queue" = still pending (saved or drafted). Applied jobs are counted
    # separately and skipped jobs are no longer pending, so neither is included.
    pending_count = sum(1 for a in applications if a.status in ("queued", "drafted"))

    return {
        "signed_in": True,
        "full_name": current_user.full_name,
        "target_role": current_user.target_role,
        "resumes_uploaded": resumes,
        "roadmaps_generated": len(roadmaps),
        "applications_in_queue": pending_count,
        "applications_applied": applied_count,
        "latest_roadmap_role": roadmaps[0].target_role if roadmaps else None,
    }
