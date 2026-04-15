import asyncio
import csv
from pathlib import Path

from sqlalchemy import select

from backend.apps.kid_basketball.infra.models import TrainingItem
from backend.shared.common.db import SessionLocal


CSV_PATH = Path("/Users/wangweitao/Work/30_EngineeringHub/.old_projects/u4to6-kid-basketball-training/.trae/content/training-items.csv")


async def main() -> None:
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"{CSV_PATH} does not exist")

    async with SessionLocal() as session:
        with CSV_PATH.open("r", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                item_id = row.get("item_id") or row.get("id")
                if not item_id:
                    continue
                existing = await session.execute(select(TrainingItem).where(TrainingItem.item_id == item_id))
                if existing.scalar_one_or_none() is not None:
                    continue
                session.add(
                    TrainingItem(
                        item_id=item_id,
                        name=row.get("name") or item_id,
                        category=row.get("category") or "BB",
                        sub_category=row.get("sub_category"),
                        level=row.get("level") or "L0",
                        template_type=row.get("template_type"),
                        target_params=row,
                        intro_script=row.get("intro_script"),
                        safety_tip=row.get("safety_tip"),
                    )
                )
        await session.commit()


if __name__ == "__main__":
    asyncio.run(main())
