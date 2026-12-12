from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# IATA: MOW — Москва, LED — Санкт-Петербург
ROUTE_MOW_FROM_LED = ("LED", "MOW")  # «Москва (из СПб)»
ROUTE_LED_FROM_MOW = ("MOW", "LED")  # «СПб (Москва)»


def routes_inline() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text="Москва (из СПб)",
                callback_data="route:LED:MOW",
            )],
            [InlineKeyboardButton(
                text="СПб (Москва)",
                callback_data="route:MOW:LED",
            )],
        ]
    )
