"""Application Tracker - track job applications and analytics."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.database import get_db
from app.models import db_models, schemas
from app.security import get_current_user

router = APIRouter(prefix="/api/application-tracker", tags=["application-tracker"])


@router.put("/{application_id}", response_model=schemas.ApplicationTrackerOut)
def update_application(
    application_id: int,
    payload: schemas.ApplicationUpdateRequest,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app = db.query(db_models.ApplicationLog).filter(
        db_models.ApplicationLog.id == application_id,
        db_models.ApplicationLog.owner_id == current_user.id,
    ).first()

    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    app.status = payload.status
    if payload.status == "applied" and not app.applied_date:
        app.applied_date = datetime.utcnow()
    if payload.interview_date:
        app.interview_date = payload.interview_date
    if payload.salary_offered:
        app.salary_offered = payload.salary_offered
    if payload.notes:
        app.notes = payload.notes

    db.commit()
    db.refresh(app)
    return app


@router.get("/all", response_model=list[schemas.ApplicationTrackerOut])
def get_all_applications(
    status: str | None = None,
    sort_by: str = "created_at",  # created_at | applied_date | interview_date | salary
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(db_models.ApplicationLog).filter(
        db_models.ApplicationLog.owner_id == current_user.id
    )

    if status:
        query = query.filter(db_models.ApplicationLog.status == status)

    if sort_by == "created_at":
        query = query.order_by(db_models.ApplicationLog.created_at.desc())
    elif sort_by == "applied_date":
        query = query.order_by(db_models.ApplicationLog.applied_date.desc())
    elif sort_by == "interview_date":
        query = query.order_by(db_models.ApplicationLog.interview_date.desc())
    elif sort_by == "salary":
        query = query.order_by(db_models.ApplicationLog.salary_offered.desc())

    return query.all()


@router.get("/analytics", response_model=schemas.AnalyticsOut)
def get_analytics(
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    apps = db.query(db_models.ApplicationLog).filter(
        db_models.ApplicationLog.owner_id == current_user.id
    ).all()

    total = len(apps)
    applied = sum(1 for a in apps if a.status == "applied")
    interviewing = sum(1 for a in apps if a.status == "interviewing")
    offered = sum(1 for a in apps if a.status == "offered")
    rejected = sum(1 for a in apps if a.status == "rejected")

    success_rate = (applied / total * 100) if total > 0 else 0

    # Calculate average time to interview
    interview_apps = [a for a in apps if a.interview_date and a.applied_date]
    avg_time_to_interview = 0
    if interview_apps:
        total_days = sum((a.interview_date - a.applied_date).days for a in interview_apps)
        avg_time_to_interview = total_days / len(interview_apps)

    # Most common status
    most_common_status = max(
        [("applied", applied), ("interviewing", interviewing), ("offered", offered), ("rejected", rejected)],
        key=lambda x: x[1]
    )[0] if total > 0 else "queued"

    # Top companies
    top_companies = [a.company for a in sorted(apps, key=lambda x: x.match_score, reverse=True)[:5]]

    return schemas.AnalyticsOut(
        total_applications=total,
        applications_applied=applied,
        applications_interviewing=interviewing,
        applications_offered=offered,
        applications_rejected=rejected,
        success_rate_pct=success_rate,
        avg_time_to_interview_days=avg_time_to_interview,
        most_common_status=most_common_status,
        top_companies=top_companies,
    )


@router.get("/timeline")
def get_timeline(
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    apps = db.query(db_models.ApplicationLog).filter(
        db_models.ApplicationLog.owner_id == current_user.id,
        db_models.ApplicationLog.applied_date != None,
    ).order_by(db_models.ApplicationLog.applied_date.desc()).all()

    timeline = []
    for app in apps:
        timeline.append({
            "id": app.id,
            "job_title": app.job_title,
            "company": app.company,
            "applied_date": app.applied_date,
            "interview_date": app.interview_date,
            "status": app.status,
            "salary_offered": app.salary_offered,
        })

    return {"timeline": timeline}


@router.get("/upcoming-interviews")
def get_upcoming_interviews(
    days_ahead: int = 30,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = datetime.utcnow()
    future = now + timedelta(days=days_ahead)

    upcoming = db.query(db_models.ApplicationLog).filter(
        db_models.ApplicationLog.owner_id == current_user.id,
        db_models.ApplicationLog.interview_date >= now,
        db_models.ApplicationLog.interview_date <= future,
    ).order_by(db_models.ApplicationLog.interview_date.asc()).all()

    return {
        "count": len(upcoming),
        "interviews": [
            {
                "id": a.id,
                "job_title": a.job_title,
                "company": a.company,
                "interview_date": a.interview_date,
                "notes": a.notes,
            }
            for a in upcoming
        ]
    }
