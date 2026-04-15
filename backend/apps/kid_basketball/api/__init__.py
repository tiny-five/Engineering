from fastapi import APIRouter

from backend.apps.kid_basketball.api import (
    assessment,
    auth,
    children,
    family,
    health,
    highlights,
    payments,
    platform,
    reports,
    training,
    videos,
    vip,
)


router = APIRouter()
router.include_router(health.router)
router.include_router(auth.router)
router.include_router(children.router)
router.include_router(training.router)
router.include_router(assessment.router)
router.include_router(reports.router)
router.include_router(family.router)
router.include_router(videos.router)
router.include_router(highlights.router)
router.include_router(payments.router)
router.include_router(vip.router)
router.include_router(platform.router)
