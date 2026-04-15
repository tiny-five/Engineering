from __future__ import annotations

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.infra.models import RefreshToken, User
from backend.shared.common.db import get_db
from backend.shared.common.security import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    hash_password,
    verify_password,
)


router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    phone: str
    code: str
    nickname: Optional[str] = None


class LoginRequest(BaseModel):
    phone: str
    password: str


class WechatLoginRequest(BaseModel):
    code: str
    openid: str
    phone: Optional[str] = None


@router.post("/register")
async def register(data: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.phone == data.phone))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Phone already registered")

    user = User(phone=data.phone, nickname=data.nickname, password_hash=hash_password(data.code))
    db.add(user)
    await db.flush()

    access_token = create_access_token(user.id)
    refresh_token, refresh_token_id = create_refresh_token(user.id)
    db.add(
        RefreshToken(
            token_id=refresh_token_id,
            token_hash=refresh_token,
            user_id=user.id,
            application_id=1,
            expires_at=datetime.utcnow(),
        )
    )
    await db.commit()
    return {"access_token": access_token, "refresh_token": refresh_token, "user": {"id": user.id, "phone": user.phone}}


@router.post("/login")
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.phone == data.phone, User.is_active == True))
    user = result.scalar_one_or_none()
    if user is None or not user.password_hash or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_token = create_access_token(user.id)
    refresh_token, _ = create_refresh_token(user.id)
    return {"access_token": access_token, "refresh_token": refresh_token, "user": {"id": user.id, "phone": user.phone}}


@router.post("/wechat/login")
async def wechat_login(data: WechatLoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.wechat_openid == data.openid))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(wechat_openid=data.openid, phone=data.phone, nickname="微信用户")
        db.add(user)
        await db.flush()
        await db.commit()

    access_token = create_access_token(user.id)
    refresh_token, _ = create_refresh_token(user.id)
    return {"access_token": access_token, "refresh_token": refresh_token, "user": {"id": user.id, "phone": user.phone}}


@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "phone": current_user.phone,
        "nickname": current_user.nickname,
        "vip_status": current_user.vip_status,
    }
