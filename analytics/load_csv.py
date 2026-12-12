import asyncio
import csv
from datetime import datetime
from pathlib import Path

from sqlalchemy import delete, select

from db.database import async_session, init_db
from db.models import PriceHistory, Route

CSV_PATH = Path("analytics/flight_price_history_2025.csv")

# Проверь соответствие direction_id -> (origin, destination)
DIRECTION_MAP: dict[int, tuple[str, str]] = {
    1: ("MOW", "LED"),
    2: ("LED", "MOW"),
}


async def load_csv() -> None:
    await init_db()

    async with async_session() as session:
        # Очищаем старую синтетику, чтобы не было дублей
        await session.execute(delete(PriceHistory))

        route_id_map: dict[int, int] = {}
        for dir_id, (origin, dest) in DIRECTION_MAP.items():
            stmt = select(Route).where(
                Route.origin == origin,
                Route.destination == dest,
            )
            route = (await session.execute(stmt)).scalar_one_or_none()
            if not route:
                route = Route(origin=origin, destination=dest, base_price=None)
                session.add(route)
                await session.flush()
            route_id_map[dir_id] = route.id

        records: list[PriceHistory] = []
        with CSV_PATH.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                dir_id = int(row["direction_id"])
                if dir_id not in route_id_map:
                    continue

                records.append(
                    PriceHistory(
                        route_id=route_id_map[dir_id],
                        departure_date=datetime.strptime(
                            row["route_date"], "%Y-%m-%d"
                        ).date(),
                        recorded_at=datetime.strptime(
                            row["measured_at"], "%Y-%m-%d"
                        ),
                        price=int(row["price"]),
                    )
                )

        # Пишем батчами, чтобы не перегружать память
        batch_size = 2000
        for i in range(0, len(records), batch_size):
            session.add_all(records[i : i + batch_size])
            await session.flush()

        await session.commit()

    print(f"Загружено {len(records)} записей из {CSV_PATH}.")


if __name__ == "__main__":
    asyncio.run(load_csv())