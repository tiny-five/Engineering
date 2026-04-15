from datetime import date, datetime, timedelta
from typing import Any

import structlog
from fastapi import Depends, FastAPI, Query
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.api import router as api_router
from backend.apps.kid_basketball.infra.models import AIUsage, Event, ExternalAPIUsage, Order, User
from backend.shared.common.db import get_db

logger = structlog.get_logger()


async def _safe_scalar(
    db: AsyncSession,
    statement: Any,
    *,
    metric_name: str,
    target_date: date,
    default: Any,
) -> Any:
    try:
        return await db.scalar(statement)
    except Exception:
        logger.exception(
            "daily_metric_query_failed",
            metric_name=metric_name,
            target_date=target_date.isoformat(),
        )
        return default


def create_app() -> FastAPI:
    app = FastAPI(title="Kid Basketball Training App")
    app.include_router(api_router, prefix="/api/v1")

    @app.get("/")
    async def root():
        return {"app": "kid_basketball", "version": "1.0.0"}

    @app.get("/ops/metrics/daily")
    async def get_daily_metrics(
        target_date: date = Query(..., alias="date"),
        db: AsyncSession = Depends(get_db),
    ):
        return await build_daily_metrics(target_date, db)

    @app.post("/ops/metrics/recompute")
    async def recompute_metrics(
        target_date: date = Query(..., alias="date"),
        reason: str = Query(...),
    ):
        logger.info("recompute_metrics", date=target_date.isoformat(), reason=reason)
        return {"status": "accepted", "date": target_date.isoformat(), "reason": reason}

    return app


async def build_daily_metrics(target_date: date, db: AsyncSession) -> dict:
    day_start = datetime.combine(target_date, datetime.min.time())
    day_end = day_start + timedelta(days=1)

    reg_count = await _safe_scalar(
        db,
        select(func.count(User.id)).where(and_(User.created_at >= day_start, User.created_at < day_end)),
        metric_name="registrations",
        target_date=target_date,
        default=0,
    )

    dau_count = await _safe_scalar(
        db,
        select(func.count(func.distinct(func.coalesce(Event.user_id, Event.anonymous_id))))
        .where(and_(Event.event_time >= day_start, Event.event_time < day_end))
        .where(Event.event_name.in_(["login_success", "app_open", "lesson_complete", "payment_success"])),
        metric_name="dau",
        target_date=target_date,
        default=0,
    )

    paid_users = await _safe_scalar(
        db,
        select(func.count(func.distinct(Order.user_id))).where(
            and_(Order.paid_at >= day_start, Order.paid_at < day_end, Order.status == "PAID")
        ),
        metric_name="paid_users",
        target_date=target_date,
        default=0,
    )

    order_count = await _safe_scalar(
        db,
        select(func.count(Order.id)).where(and_(Order.paid_at >= day_start, Order.paid_at < day_end, Order.status == "PAID")),
        metric_name="order_count",
        target_date=target_date,
        default=0,
    )

    gmv_gross = await _safe_scalar(
        db,
        select(func.sum(Order.amount)).where(
            and_(Order.paid_at >= day_start, Order.paid_at < day_end, Order.status == "PAID")
        ),
        metric_name="gmv_gross",
        target_date=target_date,
        default=0.0,
    ) or 0.0

    ai_cost = await _safe_scalar(
        db,
        select(func.sum(AIUsage.cost_amount))
        .where(and_(AIUsage.request_time >= day_start, AIUsage.request_time < day_end)),
        metric_name="ai_token_cost",
        target_date=target_date,
        default=0.0,
    ) or 0.0

    external_api_cost = await _safe_scalar(
        db,
        select(func.sum(ExternalAPIUsage.cost_amount)).where(
            and_(ExternalAPIUsage.request_time >= day_start, ExternalAPIUsage.request_time < day_end)
        ),
        metric_name="external_api_cost",
        target_date=target_date,
        default=0.0,
    ) or 0.0

    metrics_data = {
        "registrations": reg_count or 0,
        "dau": dau_count or 0,
        "paid_users": paid_users or 0,
        "order_count": order_count or 0,
        "gmv_gross": float(gmv_gross),
        "gmv_net": float(gmv_gross),
        "ai_token_cost": float(ai_cost),
        "external_api_cost": float(external_api_cost),
        "total_cost": float(ai_cost + external_api_cost),
    }

    return {
        "app_id": "kid_basketball",
        "metric_date": target_date.isoformat(),
        "metrics_version": "v1",
        "generated_at": datetime.utcnow().isoformat(),
        "data": metrics_data,
    }


app = create_app()
