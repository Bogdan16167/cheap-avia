from datetime import date, datetime

from aiogram import Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.states import BuyFlow
from bot.texts import DATE_INVALID, DATE_PAST, NO_DATA
from predictor import get_best_buy_date

router = Router()

_FORMATS = ("%d.%m.%Y", "%d.%m.%y", "%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y")


def _parse_date(text: str) -> date | None:
    text = (text or "").strip()
    for fmt in _FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


@router.message(BuyFlow.waiting_date)
async def on_date(message: Message, state: FSMContext) -> None:
    d = _parse_date(message.text or "")
    if d is None:
        await message.answer(DATE_INVALID)
        return
    if d < date.today():
        await message.answer(DATE_PAST)
        return

    data = await state.get_data()
    origin, destination = data["origin"], data["destination"]

    rec = await get_best_buy_date(origin, destination, d)
    if rec is None:
        await message.answer(
            NO_DATA.format(
                origin=origin,
                destination=destination,
                date=d.strftime("%d.%m.%Y"),
            )
        )
        await state.clear()
        return

    await message.answer(
        f"✈️ <b>{origin} → {destination}</b>, вылет {d:%d.%m.%Y}\n\n"
        f"🛒 Лучше покупать: <b>{rec.buy_date:%d.%m.%Y}</b> ({rec.time_of_day})\n"
        f"⏳ Примерно за {rec.days_before} дн. до вылета\n"
        f"💰 Ожидаемая цена: ~{rec.expected_price} ₽"
    )
    await state.clear()
