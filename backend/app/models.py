import uuid
from datetime import datetime, date as date_

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    device_uuid: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    sleep_entries: Mapped[list["SleepEntry"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    cycle_settings: Mapped["CycleSettings"] = relationship(
        back_populates="user", cascade="all, delete-orphan", uselist=False
    )


class SleepEntry(Base):
    __tablename__ = "sleep_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    date: Mapped[date_] = mapped_column(Date)
    bedtime: Mapped[datetime] = mapped_column(DateTime)
    wake_time: Mapped[datetime] = mapped_column(DateTime)
    duration_minutes: Mapped[int] = mapped_column(Integer)
    quality: Mapped[int] = mapped_column(Integer)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    doodle_uri: Mapped[str | None] = mapped_column(Text, nullable=True)
    dream_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user: Mapped["User"] = relationship(back_populates="sleep_entries")


class CycleSettings(Base):
    __tablename__ = "cycle_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    target_bedtime: Mapped[str] = mapped_column(String(5), default="22:30")
    target_wake_time: Mapped[str] = mapped_column(String(5), default="07:15")
    target_sleep_hours: Mapped[float] = mapped_column(default=8.0)
    reminder_enabled: Mapped[bool] = mapped_column(default=False)

    user: Mapped["User"] = relationship(back_populates="cycle_settings")


def new_uuid_str() -> str:
    return str(uuid.uuid4())
