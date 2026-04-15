from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.infra.models import User, Video
from backend.shared.common.config import get_settings
from backend.shared.common.db import get_db
from backend.shared.common.security import get_current_user


router = APIRouter(prefix="/videos", tags=["videos"])


class UploadUrlRequest(BaseModel):
    child_id: int
    item_id: str
    filename: str
    content_type: str = "video/mp4"


class ConfirmUploadRequest(BaseModel):
    child_id: int
    item_id: str
    storage_key: str
    duration_seconds: int
    thumbnail_key: Optional[str] = None


@router.get("")
async def list_videos(
    child_id: Optional[int] = None,
    item_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Video)
    if child_id is not None:
        query = query.where(Video.child_id == child_id)
    if item_id is not None:
        query = query.where(Video.item_id == item_id)
    result = await db.execute(query.order_by(Video.created_at.desc()))
    videos = result.scalars().all()
    return [
        {
            "id": video.id,
            "child_id": video.child_id,
            "item_id": video.item_id,
            "storage_key": video.storage_key,
            "thumbnail_key": video.thumbnail_key,
            "duration_seconds": video.duration_seconds,
        }
        for video in videos
    ]


@router.post("/upload-url")
async def get_upload_url(
    request: UploadUrlRequest,
    current_user: User = Depends(get_current_user),
):
    storage_key = f"videos/{request.child_id}/{request.item_id}/{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{request.filename}"
    expires_at = datetime.utcnow() + timedelta(hours=1)
    settings = get_settings()
    return {
        "upload_url": f"http://{settings.minio_endpoint or 'localhost:9000'}/{settings.minio_bucket}/{storage_key}",
        "storage_key": storage_key,
        "expires_at": expires_at.isoformat(),
    }


@router.post("/confirm", status_code=status.HTTP_201_CREATED)
async def confirm_upload(
    request: ConfirmUploadRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    video = Video(
        child_id=request.child_id,
        item_id=request.item_id,
        storage_key=request.storage_key,
        duration_seconds=request.duration_seconds,
        thumbnail_key=request.thumbnail_key,
    )
    db.add(video)
    await db.flush()
    await db.commit()
    return {"id": video.id, "status": "uploaded"}


@router.get("/{video_id}")
async def get_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    video = await db.scalar(select(Video).where(Video.id == video_id))
    if video is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
    return {
        "id": video.id,
        "child_id": video.child_id,
        "item_id": video.item_id,
        "storage_key": video.storage_key,
        "thumbnail_key": video.thumbnail_key,
        "duration_seconds": video.duration_seconds,
    }
