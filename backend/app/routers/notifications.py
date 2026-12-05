"""Notifications endpoint - for alerts and system messages."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import db_models, schemas
from app.security import get_current_user

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


@router.get("/", response_model=list[schemas.NotificationOut])
def get_notifications(
    unread_only: bool = False,
    limit: int = 50,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(db_models.Notification).filter(
        db_models.Notification.owner_id == current_user.id
    )

    if unread_only:
        query = query.filter(db_models.Notification.is_read == False)

    return query.order_by(db_models.Notification.created_at.desc()).limit(limit).all()


@router.put("/{notification_id}/read", response_model=schemas.NotificationOut)
def mark_as_read(
    notification_id: int,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notification = db.query(db_models.Notification).filter(
        db_models.Notification.id == notification_id,
        db_models.Notification.owner_id == current_user.id,
    ).first()

    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    notification.is_read = True
    db.commit()
    db.refresh(notification)
    return notification


@router.put("/read-all")
def mark_all_as_read(
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(db_models.Notification).filter(
        db_models.Notification.owner_id == current_user.id,
        db_models.Notification.is_read == False,
    ).update({db_models.Notification.is_read: True})

    db.commit()
    return {"message": "All notifications marked as read"}


@router.delete("/{notification_id}")
def delete_notification(
    notification_id: int,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notification = db.query(db_models.Notification).filter(
        db_models.Notification.id == notification_id,
        db_models.Notification.owner_id == current_user.id,
    ).first()

    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    db.delete(notification)
    db.commit()
    return {"message": "Notification deleted"}


@router.get("/unread-count")
def get_unread_count(
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = db.query(db_models.Notification).filter(
        db_models.Notification.owner_id == current_user.id,
        db_models.Notification.is_read == False,
    ).count()

    return {"unread_count": count}
