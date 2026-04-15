from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.infra.models import Child, SessionItemMetric, TrainingLesson, TrainingSession, User, Video
from backend.shared.common.db import get_db
from backend.shared.common.security import get_current_user


router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/daily")
async def get_daily_report(
    child_id: int,
    target_date: Optional[date] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    target_date = target_date or date.today()
    child = await db.scalar(select(Child).where(Child.id == child_id, Child.user_id == current_user.id))
    if child is None:
        return {"child_id": child_id, "date": target_date.isoformat(), "items": [], "videos": []}

    lessons = await db.execute(
        select(TrainingLesson).where(TrainingLesson.child_id == child_id, TrainingLesson.lesson_date == target_date)
    )
    lesson = lessons.scalars().first()
    if lesson is None:
        return {"child_id": child_id, "date": target_date.isoformat(), "items": [], "videos": []}

    session_rows = await db.execute(
        select(TrainingSession, SessionItemMetric)
        .join(SessionItemMetric, SessionItemMetric.session_id == TrainingSession.id, isouter=True)
        .where(TrainingSession.lesson_id == lesson.id)
    )
    items = []
    for session, metric in session_rows.all():
        items.append(
            {
                "item_id": session.item_id,
                "repeat_completed": session.repeat_completed,
                "score": metric.score if metric else None,
                "star_level": metric.star_level if metric else None,
            }
        )

    videos = await db.execute(select(Video).where(Video.child_id == child_id))
    return {
        "child_id": child_id,
        "date": target_date.isoformat(),
        "theme": "训练日",
        "total_duration": lesson.total_duration,
        "items": items,
        "videos": [{"id": video.id, "storage_key": video.storage_key} for video in videos.scalars().all()],
    }


@router.get("/summary")
async def get_report_summary(
    child_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    lesson_count = await db.scalar(select(func.count(TrainingLesson.id)).where(TrainingLesson.child_id == child_id))
    return {"child_id": child_id, "lesson_count": lesson_count or 0}
