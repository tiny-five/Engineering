from sqlalchemy.ext.asyncio import AsyncSession
from backend.apps.kid_basketball.infra.repository import BasketballRepository
from backend.apps.kid_basketball.domain.logic import TrainingDomain
from backend.apps.kid_basketball.infra.models import (
    TrainingLesson, TrainingSession, SessionItemMetric
)
from datetime import date, datetime
from typing import List, Optional

class TrainingService:
    def __init__(self, db: AsyncSession):
        self.repo = BasketballRepository(db)
        self.domain = TrainingDomain()

    async def start_new_lesson(self, child_id: int, user_id: int, item_ids: List[str]) -> Optional[TrainingLesson]:
        child = await self.repo.get_child(child_id, user_id)
        if not child:
            return None

        lesson = await self.repo.create_lesson(child_id, date.today())
        for item_id in item_ids:
            # 默认目标次数为 3，或根据孩子等级动态调整
            await self.repo.create_session(lesson.id, item_id, repeat_target=3)
        
        await self.repo.db.commit()
        return lesson

    async def complete_lesson(self, lesson_id: int, child_id: int, user_id: int, session_data: List[dict]) -> bool:
        child = await self.repo.get_child(child_id, user_id)
        if not child:
            return False

        # 批量处理训练反馈并落库
        for data in session_data:
            session_id = data.get("session_id")
            actual_count = data.get("actual_count", 0)
            target_count = data.get("target_count", 1)
            
            score = self.domain.calculate_score(actual_count, target_count)
            star_level = self.domain.score_to_star(score)
            
            # 更新 Session 状态
            # TODO: 更新 session.status 和 repeat_completed
            
            # 创建 Metric 记录
            metric = SessionItemMetric(
                session_id=session_id,
                score=score,
                star_level=star_level,
                metrics={
                    "actual_count": actual_count,
                    "target_count": target_count,
                    "duration_seconds": data.get("duration_seconds", 0)
                }
            )
            self.repo.db.add(metric)

        # 记录埋点事件 (符合规范 8.1)
        await self.repo.log_event({
            "app_id": "kid_basketball",
            "user_id": user_id,
            "event_name": "lesson_complete",
            "event_time": datetime.utcnow(),
            "properties": {"lesson_id": lesson_id, "child_id": child_id}
        })
        
        await self.repo.db.commit()
        return True
