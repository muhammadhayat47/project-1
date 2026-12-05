"""Autonomous Job Application Agent endpoints: match, draft, and track."""
import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import db_models, schemas
from app.security import get_current_user, get_current_user_optional
from app.services.coverletter_service import generate_application
from app.services.job_service import find_matching_jobs

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/autoapply", tags=["autoapply"])


@router.post("/match", response_model=schemas.JobMatchOut)
def match_jobs(payload: schemas.JobMatchRequest):
    return find_matching_jobs(
        resume_text=payload.resume_text,
        target_role=payload.target_role,
        target_location=payload.target_location,
        remote_only=payload.remote_only,
        max_results=payload.max_results,
    )


def _find_existing_entry(db: Session, owner_id: int, job: schemas.JobListing):
    """The same job (same title + company + posting link) is one queue entry,
    no matter how many times it's drafted or saved."""
    return (
        db.query(db_models.ApplicationLog)
        .filter(
            db_models.ApplicationLog.owner_id == owner_id,
            db_models.ApplicationLog.job_title == job.title,
            db_models.ApplicationLog.company == job.company,
            db_models.ApplicationLog.apply_url == job.apply_url,
        )
        .first()
    )


@router.post("/draft", response_model=schemas.ApplyOut)
def draft_application(
    payload: schemas.ApplyRequest,
    current_user: db_models.User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    result = generate_application(
        job_title=payload.job.title,
        company=payload.job.company,
        job_description=payload.job.description,
        resume_text=payload.resume_text,
        tone=payload.tone,
    )

    if current_user:
        # Re-drafting the same job (e.g. switching tone) updates its entry
        # instead of piling up duplicates in the queue.
        entry = _find_existing_entry(db, current_user.id, payload.job)
        if entry:
            entry.cover_letter = result["cover_letter"]
            if entry.status == "queued":
                entry.status = "drafted"  # never downgrade "applied" / "skipped"
        else:
            db.add(
                db_models.ApplicationLog(
                    owner_id=current_user.id,
                    job_title=payload.job.title,
                    company=payload.job.company,
                    location=payload.job.location,
                    match_score=payload.job.match_score_pct or 0.0,
                    status="drafted",
                    cover_letter=result["cover_letter"],
                    apply_url=payload.job.apply_url,
                )
            )
        db.commit()

    return result


@router.post("/queue", status_code=201)
def save_to_queue(
    job: schemas.JobListing,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Save a matched job to the queue without drafting a cover letter yet."""
    entry = _find_existing_entry(db, current_user.id, job)
    if entry:
        return {"id": entry.id, "status": entry.status, "already_saved": True}

    entry = db_models.ApplicationLog(
        owner_id=current_user.id,
        job_title=job.title,
        company=job.company,
        location=job.location,
        match_score=job.match_score_pct or 0.0,
        status="queued",
        apply_url=job.apply_url,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {"id": entry.id, "status": entry.status, "already_saved": False}


@router.get("/queue")
def get_queue(current_user: db_models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(db_models.ApplicationLog)
        .filter(db_models.ApplicationLog.owner_id == current_user.id)
        .order_by(db_models.ApplicationLog.created_at.desc())
        .all()
    )
    return {
        "queue": [
            {
                "id": r.id,
                "job_title": r.job_title,
                "company": r.company,
                "location": r.location,
                "match_score": r.match_score,
                "status": r.status,
                "apply_url": r.apply_url,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.patch("/queue/{item_id}")
def update_queue_item(
    item_id: int,
    status_value: str = Query(..., description="New status: queued, drafted, applied, or skipped"),
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    allowed = {"queued", "drafted", "applied", "skipped"}

    logger.info(f"Update queue item {item_id} to status {status_value} for user {current_user.email}")

    if status_value not in allowed:
        raise HTTPException(status_code=400, detail=f"Status must be one of {sorted(allowed)}")

    item = (
        db.query(db_models.ApplicationLog)
        .filter(db_models.ApplicationLog.id == item_id, db_models.ApplicationLog.owner_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Application not found.")

    try:
        item.status = status_value
        db.commit()
        db.refresh(item)
        logger.info(f"Successfully updated item {item_id} to status {status_value}")
        return {"id": item.id, "status": item.status}
    except Exception:
        db.rollback()
        logger.exception(f"Error updating queue item {item_id}")
        raise HTTPException(status_code=500, detail="Failed to update application status.")
