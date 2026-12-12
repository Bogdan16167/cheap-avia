CITIES = {
    "москва": "MOW",
    "мск": "MOW",
    "moscow": "MOW",
    "санкт-петербург": "LED",
    "санкт петербург": "LED",
    "спб": "LED",
    "питер": "LED",
    "петербург": "LED",
    "сочи": "AER",
    "казань": "KZN",
}

def get_iata_code(user_input: str) -> str | None:
    """Ищет IATA-код по введенному тексту. Возвращает None, если не нашел."""
    text = user_input.lower().strip()
    
    # Сначала проверяем точное совпадение
    if text in CITIES:
        return CITIES[text]
    
    # Полнотекстовый поиск (если ввели "город Москва" или "Санкт-Петербург г.")
    for city_name, code in CITIES.items():
        if city_name in text:
            return code
            
    return None
