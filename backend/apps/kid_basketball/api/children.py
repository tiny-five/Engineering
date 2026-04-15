from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.infra.models import Child, User
from backend.shared.common.db import get_db
from backend.shared.common.security import get_current_user


router = APIRouter(prefix="/children", tags=["children"])


class ChildCreateRequest(BaseModel):
    nickname: str
    name: Optional[str] = None
    gender: Optional[str] = None
    birthday: Optional[date] = None
    height_cm: Optional[int] = None
    level: Optional[str] = None


class ChildUpdateRequest(BaseModel):
    nickname: Optional[str] = None
    name: Optional[str] = None
    gender: Optional[str] = None
    birthday: Optional[date] = None
    height_cm: Optional[int] = None
    level: Optional[str] = None


@router.get("")
async def list_children(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Child).where(Child.user_id == current_user.id, Child.is_active == True))
    items = result.scalars().all()
    return [
        {
            "id": item.id,
            "nickname": item.nickname,
            "name": item.name,
            "gender": item.gender,
            "birthday": item.birthday.isoformat() if item.birthday else None,
            "height_cm": item.height_cm,
            "level": item.level,
        }
        for item in items
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_child(
    data: ChildCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    child = Child(
        user_id=current_user.id,
        nickname=data.nickname,
        name=data.name,
        gender=data.gender,
        birthday=data.birthday,
        height_cm=data.height_cm,
    )
    if data.level:
        child.level = data.level
    db.add(child)
    await db.flush()
    await db.commit()
    return {"id": child.id, "nickname": child.nickname, "level": child.level}


@router.get("/{child_id}")
async def get_child(
    child_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Child).where(Child.id == child_id, Child.user_id == current_user.id))
    child = result.scalar_one_or_none()
    if child is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")
    return {
        "id": child.id,
        "nickname": child.nickname,
        "name": child.name,
        "gender": child.gender,
        "birthday": child.birthday.isoformat() if child.birthday else None,
        "height_cm": child.height_cm,
        "level": child.level,
    }


@router.put("/{child_id}")
async def update_child(
    child_id: int,
    data: ChildUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    child = await db.scalar(select(Child).where(Child.id == child_id, Child.user_id == current_user.id))
    if child is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")

    payload = data.model_dump(exclude_unset=True)
    for key, value in payload.items():
        setattr(child, key, value)

    await db.commit()
    return {
        "id": child.id,
        "nickname": child.nickname,
        "name": child.name,
        "gender": child.gender,
        "birthday": child.birthday.isoformat() if child.birthday else None,
        "height_cm": child.height_cm,
        "level": child.level,
    }


@router.delete("/{child_id}")
async def delete_child(
    child_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    child = await db.scalar(select(Child).where(Child.id == child_id, Child.user_id == current_user.id))
    if child is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")

    child.is_active = False
    await db.commit()
    return {"status": "deleted", "child_id": child.id}
