from aiogram.fsm.state import State, StatesGroup


class BuyFlow(StatesGroup):
    waiting_route = State()
    waiting_date = State()
