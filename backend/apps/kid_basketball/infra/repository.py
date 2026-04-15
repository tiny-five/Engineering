from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update
from backend.apps.kid_basketball.infra.models import (
    User, Child, TrainingItem, TrainingLesson, TrainingSession, 
    SessionItemMetric, Event, AIUsage, Order, PaymentTransaction, DailyMetric
)
from typing import List, Optional
from datetime import date

class BasketballRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_child(self, child_id: int, user_id: int) -> Optional[Child]:
        result = await self.db.execute(
            select(Child).where(Child.id == child_id, Child.user_id == user_id, Child.is_active == True)
        )
        return result.scalar_one_or_none()

    async def get_training_items(self, category: str = None, level: str = None) -> List[TrainingItem]:
        query = select(TrainingItem).where(TrainingItem.is_active == True)
        if category:
            query = query.where(TrainingItem.category == category)
        if level:
            query = query.where(TrainingItem.level == level)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def create_lesson(self, child_id: int, lesson_date: date) -> TrainingLesson:
        lesson = TrainingLesson(child_id=child_id, lesson_date=lesson_date, status="draft")
        self.db.add(lesson)
        await self.db.flush()
        return lesson

    async def create_session(self, lesson_id: int, item_id: str, repeat_target: int) -> TrainingSession:
        session = TrainingSession(
            lesson_id=lesson_id, 
            item_id=item_id, 
            repeat_target=repeat_target,
            status="pending"
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def log_event(self, event_data: dict):
        event = Event(**event_data)
        self.db.add(event)
        await self.db.flush()

    async def log_ai_usage(self, usage_data: dict):
        usage = AIUsage(**usage_data)
        self.db.add(usage)
        await self.db.flush()
