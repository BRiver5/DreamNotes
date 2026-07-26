from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["sleep-entries"])


def _get_user_or_404(db: Session, device_uuid: str) -> models.User:
    user = db.query(models.User).filter_by(device_uuid=device_uuid).first()
    if not user:
        raise HTTPException(status_code=404, detail="Unknown device_uuid")
    return user


@router.post("/sleep-entries", response_model=schemas.SleepEntryOut)
def create_sleep_entry(payload: schemas.SleepEntryCreate, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, payload.device_uuid)

    duration = int((payload.wake_time - payload.bedtime).total_seconds() // 60)
    if duration <= 0:
        raise HTTPException(status_code=400, detail="wake_time must be after bedtime")

    entry = models.SleepEntry(
        user_id=user.id,
        date=payload.bedtime.date(),
        bedtime=payload.bedtime,
        wake_time=payload.wake_time,
        duration_minutes=duration,
        quality=payload.quality,
        note=payload.note,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/sleep-entries", response_model=list[schemas.SleepEntryOut])
def list_sleep_entries(
    device_uuid: str,
    range: str = Query(default="all", pattern="^(week|month|all)$"),
    db: Session = Depends(get_db),
):
    user = _get_user_or_404(db, device_uuid)
    q = db.query(models.SleepEntry).filter(models.SleepEntry.user_id == user.id)

    if range == "week":
        q = q.filter(models.SleepEntry.date >= date.today() - timedelta(days=6))
    elif range == "month":
        q = q.filter(models.SleepEntry.date >= date.today() - timedelta(days=29))

    return q.order_by(models.SleepEntry.date.desc()).all()


@router.put("/sleep-entries/{entry_id}", response_model=schemas.SleepEntryOut)
def update_sleep_entry(
    entry_id: int, payload: schemas.SleepEntryUpdate, db: Session = Depends(get_db)
):
    entry = db.query(models.SleepEntry).filter_by(id=entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Sleep entry not found")

    data = payload.model_dump(exclude_unset=True)
    for field in ("bedtime", "wake_time", "quality", "note", "doodle_uri", "dream_note"):
        if field in data:
            setattr(entry, field, data[field])

    if "bedtime" in data or "wake_time" in data:
        entry.date = entry.bedtime.date()
        duration = int((entry.wake_time - entry.bedtime).total_seconds() // 60)
        if duration <= 0:
            raise HTTPException(status_code=400, detail="wake_time must be after bedtime")
        entry.duration_minutes = duration

    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/sleep-entries/{entry_id}", status_code=204)
def delete_sleep_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(models.SleepEntry).filter_by(id=entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Sleep entry not found")
    db.delete(entry)
    db.commit()
