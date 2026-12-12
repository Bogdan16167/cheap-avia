# bot/states.py
from aiogram.fsm.state import State, StatesGroup

class BuyFlow(StatesGroup):
    waiting_destination = State()  # Ждем город прибытия
    waiting_origin = State()       # Ждем город отправления
    waiting_date = State()         # Ждем дату
