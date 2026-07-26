from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from .sleep_entries import _get_user_or_404

router = APIRouter(tags=["cycle-settings"])


@router.get("/cycle-settings", response_model=schemas.CycleSettingsOut)
def get_cycle_settings(device_uuid: str, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, device_uuid)
    return user.cycle_settings


@router.put("/cycle-settings", response_model=schemas.CycleSettingsOut)
def update_cycle_settings(
    device_uuid: str, payload: schemas.CycleSettingsUpdate, db: Session = Depends(get_db)
):
    user = _get_user_or_404(db, device_uuid)
    settings = user.cycle_settings
    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(settings, field, value)
    db.commit()
    db.refresh(settings)
    return settings
