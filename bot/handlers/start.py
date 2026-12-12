from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from bot.keyboards import routes_inline
from bot.states import BuyFlow
from bot.texts import GREETING, ASK_DATE, ROUTE_WAIT, CANCELLED

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(BuyFlow.waiting_route)
    await message.answer(GREETING, reply_markup=routes_inline())


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(CANCELLED)


@router.message(BuyFlow.waiting_route)
async def route_fallback(message: Message) -> None:
    await message.answer(ROUTE_WAIT, reply_markup=routes_inline())


@router.callback_query(BuyFlow.waiting_route, F.data.startswith("route:"))
async def on_route(callback: CallbackQuery, state: FSMContext) -> None:
    _, origin, destination = callback.data.split(":")
    await state.update_data(origin=origin, destination=destination)
    await state.set_state(BuyFlow.waiting_date)

    await callback.message.edit_text(
        f"Выбрано: <b>{origin} → {destination}</b>\n\n{ASK_DATE}",
        reply_markup=None,
    )
    await callback.answer()
