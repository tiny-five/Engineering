from datetime import datetime, timedelta
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.infra.models import FamilyInvite, FamilyMember, User, VisitRecord
from backend.shared.common.db import get_db
from backend.shared.common.security import get_current_user


router = APIRouter(prefix="/family", tags=["family"])


class InviteRequest(BaseModel):
    child_id: int
    phone: str
    permission: str = "viewer"


@router.get("/members")
async def list_family_members(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(FamilyMember).where(FamilyMember.user_id == current_user.id))
    members = result.scalars().all()
    return {"members": [{"id": m.id, "name": m.name, "role": m.role, "permission": m.permission} for m in members]}


@router.post("/invite", status_code=status.HTTP_201_CREATED)
async def invite_family_member(
    data: InviteRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    invite = FamilyInvite(
        invite_code=f"INVITE_{uuid4().hex[:8].upper()}",
        child_id=data.child_id,
        phone=data.phone,
        permission=data.permission,
        expires_at=datetime.utcnow() + timedelta(hours=1),
    )
    db.add(invite)
    await db.flush()
    await db.commit()
    return {"invite_code": invite.invite_code, "expires_at": invite.expires_at.isoformat()}


@router.get("/visit-records")
async def get_visit_records(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(VisitRecord).order_by(VisitRecord.created_at.desc()).limit(20))
    records = result.scalars().all()
    return {"records": [{"id": r.id, "action": r.action, "created_at": r.created_at.isoformat()} for r in records]}
