from datetime import date, timedelta

from sqlalchemy.orm import Session

from .. import models


def _entries_since(db: Session, user_id: int, since: date) -> list[models.SleepEntry]:
    return (
        db.query(models.SleepEntry)
        .filter(models.SleepEntry.user_id == user_id, models.SleepEntry.date >= since)
        .order_by(models.SleepEntry.date.asc())
        .all()
    )


def _trend_series(entries: list[models.SleepEntry], days: int, today: date) -> list[dict]:
    by_date = {e.date: e for e in entries}
    series = []
    for offset in range(days - 1, -1, -1):
        d = today - timedelta(days=offset)
        entry = by_date.get(d)
        series.append(
            {
                "date": d,
                "duration_minutes": entry.duration_minutes if entry else None,
                "quality": entry.quality if entry else None,
            }
        )
    return series


def _current_streak(all_entries: list[models.SleepEntry], today: date) -> int:
    dates = {e.date for e in all_entries}
    streak = 0
    cursor = today
    # A streak counts consecutive nights up to today or yesterday (today's
    # entry may not exist yet if the user hasn't logged tonight).
    if cursor not in dates:
        cursor -= timedelta(days=1)
    while cursor in dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def compute_stats(db: Session, user_id: int) -> dict:
    today = date.today()
    all_entries = (
        db.query(models.SleepEntry)
        .filter(models.SleepEntry.user_id == user_id)
        .order_by(models.SleepEntry.date.asc())
        .all()
    )

    if not all_entries:
        return {
            "average_duration_minutes": None,
            "average_quality_pct": None,
            "current_streak": 0,
            "best_night": None,
            "worst_night": None,
            "weekly_trend": _trend_series([], 7, today),
            "monthly_trend": _trend_series([], 30, today),
            "entry_count": 0,
        }

    recent = _entries_since(db, user_id, today - timedelta(days=29))
    avg_duration = sum(e.duration_minutes for e in recent) / len(recent)
    avg_quality_pct = (sum(e.quality for e in recent) / len(recent)) / 5 * 100

    best = max(all_entries, key=lambda e: (e.quality, e.duration_minutes))
    worst = min(all_entries, key=lambda e: (e.quality, e.duration_minutes))

    return {
        "average_duration_minutes": round(avg_duration, 1),
        "average_quality_pct": round(avg_quality_pct, 1),
        "current_streak": _current_streak(all_entries, today),
        "best_night": best,
        "worst_night": worst,
        "weekly_trend": _trend_series(all_entries, 7, today),
        "monthly_trend": _trend_series(all_entries, 30, today),
        "entry_count": len(all_entries),
    }
