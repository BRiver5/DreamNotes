from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["users"])


def get_or_create_user(db: Session, device_uuid: str) -> models.User:
    user = db.query(models.User).filter_by(device_uuid=device_uuid).first()
    if user:
        return user
    user = models.User(device_uuid=device_uuid)
    db.add(user)
    db.flush()
    db.add(models.CycleSettings(user_id=user.id))
    db.commit()
    db.refresh(user)
    return user


@router.post("/users", response_model=schemas.UserOut)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    return get_or_create_user(db, payload.device_uuid)
