from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

import structlog
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.domain.logic import TrainingDomain
from backend.apps.kid_basketball.infra.models import Child, SessionItemMetric, TrainingItem, TrainingLesson, TrainingSession, User
from backend.shared.common.db import get_db
from backend.shared.common.security import get_current_user


router = APIRouter(prefix="/training", tags=["training"])
logger = structlog.get_logger()


class SessionFeedbackRequest(BaseModel):
    item_id: str
    target_count: int
    actual_count: int
    duration_seconds: Optional[int] = None


class CompleteLessonRequest(BaseModel):
    child_id: int
    lesson_date: Optional[date] = None
    total_duration_seconds: Optional[int] = None
    items: list[SessionFeedbackRequest]


class ListLessonsResponseItem(BaseModel):
    lesson_id: int
    lesson_date: str
    status: str
    total_duration_seconds: Optional[int] = None
    completed_at: Optional[str] = None
    sessions_count: int


class LessonSessionResponseItem(BaseModel):
    session_id: int
    item_id: str
    item_name: Optional[str] = None
    category: Optional[str] = None
    level: Optional[str] = None
    repeat_target: int
    repeat_completed: int
    score: Optional[int] = None
    star_level: Optional[int] = None
    duration_seconds: Optional[int] = None


class LessonDetailResponse(BaseModel):
    lesson_id: int
    child_id: int
    lesson_date: str
    status: str
    total_duration_seconds: Optional[int] = None
    completed_at: Optional[str] = None
    items: list[LessonSessionResponseItem]


@router.get("/items")
async def list_training_items(
    category: Optional[str] = None,
    level: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(TrainingItem).where(TrainingItem.is_active == True)
    if category:
        query = query.where(TrainingItem.category == category)
    if level:
        query = query.where(TrainingItem.level == level)
    result = await db.execute(query.order_by(TrainingItem.id))
    items = result.scalars().all()
    return [
        {
            "item_id": item.item_id,
            "name": item.name,
            "category": item.category,
            "level": item.level,
            "template_type": item.template_type,
            "sub_category": item.sub_category,
            "target_params": item.target_params,
            "intro_script": item.intro_script,
            "safety_tip": item.safety_tip,
        }
        for item in items
    ]


@router.get("/lessons/recommended")
async def get_recommended_lessons(
    child_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    child_result = await db.execute(select(Child).where(Child.id == child_id, Child.user_id == current_user.id))
    if child_result.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")

    result = await db.execute(select(TrainingItem).where(TrainingItem.is_active == True).limit(8))
    items = result.scalars().all()
    return {
        "child_id": child_id,
        "lesson_date": date.today().isoformat(),
        "items": [
            {"item_id": item.item_id, "name": item.name, "category": item.category, "level": item.level}
            for item in items
        ],
    }


@router.post("/lessons/complete")
async def complete_lesson(
    data: CompleteLessonRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        async with db.begin():
            child_result = await db.execute(select(Child).where(Child.id == data.child_id, Child.user_id == current_user.id))
            child = child_result.scalar_one_or_none()
            if child is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")

            lesson = TrainingLesson(
                child_id=data.child_id,
                lesson_date=data.lesson_date or date.today(),
                status="completed",
                total_duration=data.total_duration_seconds,
                completed_at=datetime.utcnow(),
            )

            for item_feedback in data.items:
                score = TrainingDomain.calculate_score(item_feedback.actual_count, item_feedback.target_count)
                star_level = TrainingDomain.score_to_star(score)
                lesson.sessions.append(
                    TrainingSession(
                        item_id=item_feedback.item_id,
                        repeat_target=item_feedback.target_count,
                        repeat_completed=item_feedback.actual_count,
                        status="completed",
                        metrics=[
                            SessionItemMetric(
                                score=score,
                                star_level=star_level,
                                metrics={
                                    "target_count": item_feedback.target_count,
                                    "actual_count": item_feedback.actual_count,
                                    "duration_seconds": item_feedback.duration_seconds,
                                },
                            )
                        ],
                    )
                )

            db.add(lesson)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception(
            "complete_lesson_failed",
            child_id=data.child_id,
            user_id=current_user.id,
            items_count=len(data.items),
        )
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to complete lesson") from exc

    return {"status": "saved", "lesson_id": lesson.id, "completed_sessions": len(data.items)}


@router.get("/lessons", response_model=List[ListLessonsResponseItem])
async def list_lessons(
    child_id: int,
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    child = await db.scalar(select(Child).where(Child.id == child_id, Child.user_id == current_user.id))
    if child is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")

    limit = max(1, min(limit, 100))
    offset = max(0, offset)

    rows = await db.execute(
        select(
            TrainingLesson,
            func.count(TrainingSession.id).label("sessions_count"),
        )
        .join(TrainingSession, TrainingSession.lesson_id == TrainingLesson.id, isouter=True)
        .where(TrainingLesson.child_id == child_id)
        .group_by(TrainingLesson.id)
        .order_by(TrainingLesson.lesson_date.desc(), TrainingLesson.id.desc())
        .limit(limit)
        .offset(offset)
    )

    result: list[ListLessonsResponseItem] = []
    for lesson, sessions_count in rows.all():
        result.append(
            ListLessonsResponseItem(
                lesson_id=lesson.id,
                lesson_date=lesson.lesson_date.isoformat(),
                status=lesson.status,
                total_duration_seconds=lesson.total_duration,
                completed_at=lesson.completed_at.isoformat() if lesson.completed_at else None,
                sessions_count=int(sessions_count or 0),
            )
        )
    return result


@router.get("/lessons/{lesson_id}", response_model=LessonDetailResponse)
async def get_lesson_detail(
    lesson_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    lesson = await db.scalar(
        select(TrainingLesson)
        .join(Child, Child.id == TrainingLesson.child_id)
        .where(TrainingLesson.id == lesson_id, Child.user_id == current_user.id)
    )
    if lesson is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")

    session_rows = await db.execute(
        select(TrainingSession, SessionItemMetric, TrainingItem)
        .join(TrainingItem, TrainingItem.item_id == TrainingSession.item_id, isouter=True)
        .join(SessionItemMetric, SessionItemMetric.session_id == TrainingSession.id, isouter=True)
        .where(TrainingSession.lesson_id == lesson.id)
        .order_by(TrainingSession.id)
    )

    items: list[LessonSessionResponseItem] = []
    for session, metric, item in session_rows.all():
        duration_seconds = None
        if metric and isinstance(metric.metrics, dict):
            duration_seconds = metric.metrics.get("duration_seconds")
        items.append(
            LessonSessionResponseItem(
                session_id=session.id,
                item_id=session.item_id,
                item_name=item.name if item else None,
                category=item.category if item else None,
                level=item.level if item else None,
                repeat_target=session.repeat_target,
                repeat_completed=session.repeat_completed,
                score=metric.score if metric else None,
                star_level=metric.star_level if metric else None,
                duration_seconds=duration_seconds,
            )
        )

    return LessonDetailResponse(
        lesson_id=lesson.id,
        child_id=lesson.child_id,
        lesson_date=lesson.lesson_date.isoformat(),
        status=lesson.status,
        total_duration_seconds=lesson.total_duration,
        completed_at=lesson.completed_at.isoformat() if lesson.completed_at else None,
        items=items,
    )
