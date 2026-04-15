from __future__ import annotations

import secrets
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.infra.models import Highlight, User
from backend.shared.common.db import get_db
from backend.shared.common.security import get_current_user


router = APIRouter(prefix="/highlights", tags=["highlights"])


class GenerateHighlightRequest(BaseModel):
    child_id: int
    date: str
    title: Optional[str] = None
    video_ids: list[int]


@router.post("/generate", status_code=status.HTTP_202_ACCEPTED)
async def generate_highlight(
    data: GenerateHighlightRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    highlight_id = f"hl_{data.date.replace('-', '')}_{data.child_id}"
    highlight = await db.scalar(select(Highlight).where(Highlight.highlight_id == highlight_id))
    if highlight is None:
        highlight = Highlight(
            child_id=data.child_id,
            highlight_id=highlight_id,
            title=data.title,
            date=data.date,
            video_ids=data.video_ids,
            status="generating",
        )
        db.add(highlight)
    else:
        highlight.video_ids = data.video_ids
        highlight.status = "generating"
    await db.flush()
    await db.commit()
    return {"highlight_id": highlight.highlight_id, "status": highlight.status, "estimated_time": 30}


@router.get("/{highlight_id}/preview")
async def get_highlight_preview(
    highlight_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    highlight = await db.scalar(select(Highlight).where(Highlight.highlight_id == highlight_id))
    if highlight is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Highlight not found")
    return {
        "highlight_id": highlight.highlight_id,
        "title": highlight.title,
        "date": highlight.date,
        "video_count": len(highlight.video_ids or []),
        "status": highlight.status,
        "video_url": highlight.storage_key,
    }


@router.post("/{highlight_id}/share")
async def share_highlight(
    highlight_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    highlight = await db.scalar(select(Highlight).where(Highlight.highlight_id == highlight_id))
    if highlight is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Highlight not found")
    if not highlight.share_token:
        highlight.share_token = f"share_{secrets.token_hex(8)}"
        await db.commit()
    return {"share_token": highlight.share_token, "share_url": f"/share/highlight/{highlight.share_token}"}
