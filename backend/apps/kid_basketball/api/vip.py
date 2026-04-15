from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.infra.models import User, VipMember
from backend.shared.common.db import get_db
from backend.shared.common.security import get_current_user


router = APIRouter(prefix="/vip", tags=["vip"])


@router.get("/status")
async def get_vip_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    membership = await db.scalar(select(VipMember).where(VipMember.user_id == current_user.id))
    return {
        "vip_status": current_user.vip_status,
        "membership": {
            "product_id": membership.product_id,
            "status": membership.status,
            "expire_date": membership.expire_date.isoformat(),
        }
        if membership
        else None,
    }
