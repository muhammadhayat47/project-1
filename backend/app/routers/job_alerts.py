"""Job Alerts - custom alerts for job matches."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import db_models, schemas
from app.security import get_current_user

router = APIRouter(prefix="/api/job-alerts", tags=["job-alerts"])


@router.post("/create", response_model=schemas.JobAlertOut)
def create_job_alert(
    payload: schemas.JobAlertRequest,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = db_models.JobAlert(
        owner_id=current_user.id,
        role=payload.role,
        location=payload.location,
        min_salary=payload.min_salary,
        max_salary=payload.max_salary,
        keywords=payload.keywords,
        frequency=payload.frequency,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


@router.get("/", response_model=list[schemas.JobAlertOut])
def get_job_alerts(
    active_only: bool = True,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(db_models.JobAlert).filter(
        db_models.JobAlert.owner_id == current_user.id
    )

    if active_only:
        query = query.filter(db_models.JobAlert.is_active == True)

    return query.order_by(db_models.JobAlert.created_at.desc()).all()


@router.get("/{alert_id}", response_model=schemas.JobAlertOut)
def get_job_alert(
    alert_id: int,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = db.query(db_models.JobAlert).filter(
        db_models.JobAlert.id == alert_id,
        db_models.JobAlert.owner_id == current_user.id,
    ).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return alert


@router.put("/{alert_id}", response_model=schemas.JobAlertOut)
def update_job_alert(
    alert_id: int,
    payload: schemas.JobAlertRequest,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = db.query(db_models.JobAlert).filter(
        db_models.JobAlert.id == alert_id,
        db_models.JobAlert.owner_id == current_user.id,
    ).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.role = payload.role
    alert.location = payload.location
    alert.min_salary = payload.min_salary
    alert.max_salary = payload.max_salary
    alert.keywords = payload.keywords
    alert.frequency = payload.frequency

    db.commit()
    db.refresh(alert)
    return alert


@router.put("/{alert_id}/toggle")
def toggle_job_alert(
    alert_id: int,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = db.query(db_models.JobAlert).filter(
        db_models.JobAlert.id == alert_id,
        db_models.JobAlert.owner_id == current_user.id,
    ).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.is_active = not alert.is_active
    db.commit()
    return {"id": alert.id, "is_active": alert.is_active}


@router.delete("/{alert_id}")
def delete_job_alert(
    alert_id: int,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = db.query(db_models.JobAlert).filter(
        db_models.JobAlert.id == alert_id,
        db_models.JobAlert.owner_id == current_user.id,
    ).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    db.delete(alert)
    db.commit()
    return {"message": "Alert deleted"}
