"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_TOTAL_THRESHOLD = 1000
MEDIUM_TOTAL_THRESHOLD = 500
CUSTOMER_DISCOUNTS = {
    "regular": (0.10, 0.05),
    "vip": (0.15, 0.10),
    "staff": (0.20, 0.15),
}

WELCOME_PROMO_CODE = "WELCOME"
WELCOME_DISCOUNT_RATE = 0.05
SPRING_PROMO_CODE = "SPRING"
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT_AMOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
DELIVERY_RATES = {
    "local": (0, 0),
    "national": (0, 60),
}
DEFAULT_DELIVERY_RATES = (100, 150)


def calculate_order_total(items, customer_type, promo_code, region):
    total = 0
    for item in items:
        if item["quantity"] > 0 and item["price"] > 0:
            line = item["price"] * item["quantity"]
            if item["quantity"] >= BULK_QUANTITY_THRESHOLD:
                line = line - line * BULK_DISCOUNT_RATE
            total = total + line

    high_rate, medium_rate = CUSTOMER_DISCOUNTS.get(customer_type, (0.0, 0.0))
    if total > HIGH_TOTAL_THRESHOLD:
        total = total - total * high_rate
    elif total > MEDIUM_TOTAL_THRESHOLD:
        total = total - total * medium_rate

    if promo_code == WELCOME_PROMO_CODE:
        total = total - total * WELCOME_DISCOUNT_RATE
    if promo_code == SPRING_PROMO_CODE and total > SPRING_MIN_TOTAL:
        total = total - SPRING_DISCOUNT_AMOUNT

    high_delivery, standard_delivery = DELIVERY_RATES.get(region, DEFAULT_DELIVERY_RATES)
    delivery = high_delivery if total > FREE_DELIVERY_THRESHOLD else standard_delivery

    total = total + delivery
    if total < 0:
        total = 0
    return round(total, 2)
