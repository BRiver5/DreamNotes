from datetime import date as date_, datetime

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    device_uuid: str


class UserOut(BaseModel):
    id: int
    device_uuid: str
    created_at: datetime

    class Config:
        from_attributes = True


class SleepEntryCreate(BaseModel):
    device_uuid: str
    bedtime: datetime
    wake_time: datetime
    quality: int = Field(ge=1, le=5)
    note: str | None = None


class SleepEntryUpdate(BaseModel):
    bedtime: datetime | None = None
    wake_time: datetime | None = None
    quality: int | None = Field(default=None, ge=1, le=5)
    note: str | None = None
    doodle_uri: str | None = None
    dream_note: str | None = None


class SleepEntryOut(BaseModel):
    id: int
    date: date_
    bedtime: datetime
    wake_time: datetime
    duration_minutes: int
    quality: int
    note: str | None
    doodle_uri: str | None
    dream_note: str | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WeeklyPoint(BaseModel):
    date: date_
    duration_minutes: int | None
    quality: int | None


class StatsOut(BaseModel):
    average_duration_minutes: float | None
    average_quality_pct: float | None
    current_streak: int
    best_night: SleepEntryOut | None
    worst_night: SleepEntryOut | None
    weekly_trend: list[WeeklyPoint]
    monthly_trend: list[WeeklyPoint]
    entry_count: int


class CycleSettingsOut(BaseModel):
    target_bedtime: str
    target_wake_time: str
    target_sleep_hours: float
    reminder_enabled: bool

    class Config:
        from_attributes = True


class CycleSettingsUpdate(BaseModel):
    target_bedtime: str | None = None
    target_wake_time: str | None = None
    target_sleep_hours: float | None = None
    reminder_enabled: bool | None = None
