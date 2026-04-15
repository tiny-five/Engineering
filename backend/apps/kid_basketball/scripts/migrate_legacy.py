import asyncio
import os

from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from backend.apps.kid_basketball.infra.models import Base, Child, TrainingItem, User
from backend.shared.common.config import get_settings
from backend.shared.common.db import SessionLocal


OLD_DATABASE_URL = os.getenv("OLD_DATABASE_URL")


async def migrate_users_and_children() -> None:
    if not OLD_DATABASE_URL:
        raise RuntimeError("OLD_DATABASE_URL is required")

    old_engine = create_async_engine(OLD_DATABASE_URL, future=True)
    old_session_factory = async_sessionmaker(old_engine, expire_on_commit=False)

    async with old_session_factory() as old_session, SessionLocal() as new_session:
        user_rows = await old_session.execute(select(User))
        for user in user_rows.scalars().all():
            exists = await new_session.execute(select(User).where(User.id == user.id))
            if exists.scalar_one_or_none() is None:
                new_session.add(
                    User(
                        id=user.id,
                        phone=user.phone,
                        password_hash=user.password_hash,
                        wechat_openid=user.wechat_openid,
                        nickname=user.nickname,
                        avatar_url=user.avatar_url,
                        vip_status=user.vip_status,
                        vip_expire_date=user.vip_expire_date,
                        is_active=user.is_active,
                    )
                )

        child_rows = await old_session.execute(select(Child))
        for child in child_rows.scalars().all():
            exists = await new_session.execute(select(Child).where(Child.id == child.id))
            if exists.scalar_one_or_none() is None:
                new_session.add(
                    Child(
                        id=child.id,
                        user_id=child.user_id,
                        nickname=child.nickname,
                        name=child.name,
                        gender=child.gender,
                        birthday=child.birthday,
                        height_cm=child.height_cm,
                        level=child.level,
                        is_active=child.is_active,
                    )
                )

        await new_session.commit()


async def main() -> None:
    await migrate_users_and_children()


if __name__ == "__main__":
    asyncio.run(main())
