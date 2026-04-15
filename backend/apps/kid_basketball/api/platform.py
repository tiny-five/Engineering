from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.infra.models import PlatformAgreementConfig, PlatformApplication
from backend.shared.common.db import get_db


router = APIRouter(prefix="/platform", tags=["platform"])


@router.get("/bootstrap")
async def bootstrap(db: AsyncSession = Depends(get_db)):
    application = await db.scalar(select(PlatformApplication).where(PlatformApplication.app_id == "kid_basketball"))
    agreement = None
    if application is not None:
        agreement = await db.scalar(
            select(PlatformAgreementConfig).where(PlatformAgreementConfig.application_id == application.id)
        )

    return {
        "app_id": "kid_basketball",
        "application": {
            "name": application.name,
            "status": application.status,
        }
        if application
        else None,
        "agreement_version": agreement.agreement_version if agreement else "1.0",
    }
