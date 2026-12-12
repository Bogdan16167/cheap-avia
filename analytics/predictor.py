from dataclasses import dataclass
from datetime import date, timedelta
from sqlalchemy import extract, select

from db.database import async_session
from db.models import PriceHistory, Route


@dataclass
class BuyRecommendation:
    buy_date: date
    time_of_day: str       # "утром" / "вечером"
    expected_price: int
    days_before: int


async def get_best_buy_date(
    origin: str,
    destination: str,
    departure_date: date,
) -> BuyRecommendation | None:
    """
    Возвращает самую выгодную дату и время суток для покупки билета
    на основе истории цен из PostgreSQL.
    """
    async with async_session() as session:
        route_stmt = select(Route).where(
            Route.origin == origin.upper(),
            Route.destination == destination.upper(),
        )
        route = (await session.execute(route_stmt)).scalar_one_or_none()
        if not route:
            return None

        # Берём историю за тот же месяц (из прошлых лет)
        prices_stmt = select(PriceHistory).where(
            PriceHistory.route_id == route.id,
            extract("month", PriceHistory.departure_date) == departure_date.month,
        )
        rows = (await session.execute(prices_stmt)).scalars().all()
        if not rows:
            return None

        # Группируем по (сколько дней до вылета, время суток) и ищем минимальную среднюю цену
        buckets: dict[tuple[int, str], list[int]] = {}
        for row in rows:
            days_left = (row.departure_date - row.recorded_at.date()).days
            if days_left < 0:
                continue
            period = "вечером" if row.recorded_at.hour >= 18 else "утром"
            buckets.setdefault((days_left, period), []).append(row.price)

        if not buckets:
            return None

        best_key, best_prices = min(
            buckets.items(),
            key=lambda item: sum(item[1]) / len(item[1]),
        )
        best_days_left, best_period = best_key
        avg_price = int(sum(best_prices) / len(best_prices))

        return BuyRecommendation(
            buy_date=departure_date - timedelta(days=best_days_left),
            time_of_day=best_period,
            expected_price=avg_price,
            days_before=best_days_left,
        )