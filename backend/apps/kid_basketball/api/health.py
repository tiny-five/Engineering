from fastapi import APIRouter


router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health():
    return {"status": "ok", "app": "kid_basketball"}
