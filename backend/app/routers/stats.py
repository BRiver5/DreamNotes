from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..services.stats import compute_stats
from .sleep_entries import _get_user_or_404

router = APIRouter(tags=["stats"])


@router.get("/stats", response_model=schemas.StatsOut)
def get_stats(device_uuid: str, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, device_uuid)
    return compute_stats(db, user.id)
