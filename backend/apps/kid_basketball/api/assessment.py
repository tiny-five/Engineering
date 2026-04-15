from collections import defaultdict
from typing import Optional

import structlog
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.domain.logic import TrainingDomain
from backend.apps.kid_basketball.infra.models import Child, SessionItemMetric, TrainingItem, TrainingLesson, TrainingSession, User
from backend.shared.common.db import get_db
from backend.shared.common.security import get_current_user


router = APIRouter(prefix="/assessment", tags=["assessment"])
logger = structlog.get_logger()

PHYSICAL_RADAR_KEYS = ("balance", "coordination", "speed")
BASKETBALL_RADAR_KEYS = ("dribbling", "shooting", "passing")
RADAR_DIMENSION_ALIASES = {
    "balance": {
        "balance",
        "stability",
        "single_leg",
        "singleleg",
        "physical",
        "stable",
        "稳定与平衡",
        "单脚平衡",
        "动态平衡",
        "平衡走",
        "核心稳定",
        "下肢力量",
        "基础力量",
    },
    "coordination": {
        "coordination",
        "warmup",
        "game",
        "rhythm",
        "reaction",
        "协调",
        "协调性",
        "跨步协调",
        "起停反应",
        "节奏变化",
        "跟随与控制",
    },
    "speed": {
        "speed",
        "movement",
        "run",
        "agility",
        "移动能力",
        "直线移动",
        "折返",
        "绕圈",
        "变向绕障碍",
        "侧向移动",
        "后退移动",
        "急停控制",
        "定向移动",
    },
    "dribbling": {
        "dribble",
        "dribbling",
        "control",
        "ball_control",
        "运球",
        "控球",
        "拍球",
    },
    "shooting": {
        "shoot",
        "shooting",
        "shot",
        "投篮",
        "投准",
        "出手",
    },
    "passing": {
        "pass",
        "passing",
        "ball",
        "ballfeel",
        "ball_feel",
        "传球",
        "球感",
    },
}


def _normalize_radar_token(value: Optional[str]) -> str:
    if not value:
        return ""
    return value.strip().lower().replace("-", "_").replace(" ", "_")


def _resolve_radar_dimension(
    category: Optional[str],
    sub_category: Optional[str],
    *,
    score: Optional[int] = None,
) -> Optional[str]:
    normalized_sub_category = _normalize_radar_token(sub_category)
    normalized_category = _normalize_radar_token(category)
    if not normalized_category and not normalized_sub_category:
        logger.warning("radar_dimension_empty", category=category, sub_category=sub_category, score=score)
        return None

    for token in (normalized_sub_category, normalized_category):
        if not token:
            continue
        for dimension, aliases in RADAR_DIMENSION_ALIASES.items():
            if token == dimension or token in aliases:
                return dimension

    logger.warning("radar_dimension_unmapped", category=category, sub_category=sub_category, score=score)
    return None


@router.get("/radar")
async def get_radar_chart(
    child_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    child = await db.scalar(select(Child).where(Child.id == child_id, Child.user_id == current_user.id))
    if child is None:
        return {"child_id": child_id, "physical": {}, "basketball": {}}

    rows = await db.execute(
        select(TrainingItem.category, TrainingItem.sub_category, SessionItemMetric.score)
        .join(TrainingSession, TrainingSession.id == SessionItemMetric.session_id)
        .join(TrainingLesson, TrainingLesson.id == TrainingSession.lesson_id)
        .join(Child, Child.id == TrainingLesson.child_id)
        .join(TrainingItem, TrainingItem.item_id == TrainingSession.item_id)
        .where(TrainingLesson.child_id == child_id, Child.user_id == current_user.id)
    )
    dimension_scores: dict[str, list[int]] = defaultdict(list)
    for category, sub_category, score in rows.all():
        if score is None:
            continue
        dimension = _resolve_radar_dimension(category, sub_category, score=score)
        if dimension is None:
            continue
        dimension_scores[dimension].append(score)

    return {
        "child_id": child_id,
        "physical": {
            key: TrainingDomain.calculate_radar_averages(dimension_scores.get(key, []))
            for key in PHYSICAL_RADAR_KEYS
        },
        "basketball": {
            key: TrainingDomain.calculate_radar_averages(dimension_scores.get(key, []))
            for key in BASKETBALL_RADAR_KEYS
        },
    }
