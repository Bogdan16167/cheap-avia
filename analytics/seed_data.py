import asyncio
import random
from datetime import date, datetime, timedelta
from sqlalchemy import select

from db.database import async_session, init_db
from db.models import PriceHistory, Route

ROUTES = [
    ("MOW", "AER", 6500),  # Москва -> Сочи
    ("AER", "MOW", 6500),  # Сочи -> Москва
    ("MOW", "LED", 4200),  # Москва -> СПб
    ("MOW", "KZN", 4800),  # Москва -> Казань
]


def _days_left_coef(days_left: int) -> float:
    if days_left > 50:
        return 1.05
    if 18 <= days_left <= 30:
        return 0.82  # Оптимальное окно покупки
    if 10 <= days_left < 18:
        return 1.15
    return 1.55


async def seed() -> None:
    await init_db()
    random.seed(42)

    async with async_session() as session:
        for origin, dest, base_price in ROUTES:
            stmt = select(Route).where(Route.origin == origin, Route.destination == dest)
            route = (await session.execute(stmt)).scalar_one_or_none()
            if not route:
                route = Route(origin=origin, destination=dest, base_price=base_price)
                session.add(route)
                await session.flush()

            # Генерируем историю вылетов на январь за 2025 и 2026 годы
            records: list[PriceHistory] = []
            for year in (2025, 2026):
                for day in range(10, 26):
                    dep_date = date(year, 1, day)
                    for days_left in range(60, 1, -3):
                        for hour in (10, 21):  # Утро и вечер
                            rec_dt = datetime.combine(
                                dep_date - timedelta(days=days_left),
                                datetime.min.time(),
                            ).replace(hour=hour)
                            time_coef = 0.94 if hour == 21 else 1.03
                            noise = random.uniform(0.95, 1.05)
                            price = int(base_price * _days_left_coef(days_left) * time_coef * noise)

                            records.append(
                                PriceHistory(
                                    route_id=route.id,
                                    departure_date=dep_date,
                                    recorded_at=rec_dt,
                                    price=price,
                                )
                            )
            session.add_all(records)
        await session.commit()
    print("Тестовые данные успешно загружены в PostgreSQL.")


if __name__ == "__main__":
    asyncio.run(seed())