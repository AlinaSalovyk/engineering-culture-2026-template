"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

from typing import NamedTuple


class DiscountTier(NamedTuple):
    """Ставки знижки клієнта залежно від порогу суми замовлення."""

    above_high: float
    above_medium: float


class DeliveryRate(NamedTuple):
    """Тарифи доставки понад поріг і до порогу знижки."""

    above_threshold: int
    up_to_threshold: int


BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_TOTAL_THRESHOLD = 1000
MEDIUM_TOTAL_THRESHOLD = 500
CUSTOMER_DISCOUNTS = {
    "regular": DiscountTier(above_high=0.10, above_medium=0.05),
    "vip": DiscountTier(above_high=0.15, above_medium=0.10),
    "staff": DiscountTier(above_high=0.20, above_medium=0.15),
}

WELCOME_PROMO_CODE = "WELCOME"
WELCOME_DISCOUNT_RATE = 0.05
SPRING_PROMO_CODE = "SPRING"
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT_AMOUNT = 50

DELIVERY_DISCOUNT_THRESHOLD = 800
DELIVERY_RATES = {
    "local": DeliveryRate(above_threshold=0, up_to_threshold=0),
    "national": DeliveryRate(above_threshold=0, up_to_threshold=60),
    "international": DeliveryRate(above_threshold=100, up_to_threshold=150),
}
DEFAULT_DELIVERY_RATE = DeliveryRate(above_threshold=100, up_to_threshold=150)


def _calculate_line_total(item):
    """Обчислити вартість позиції з урахуванням оптової знижки."""
    quantity = item["quantity"]
    price = item["price"]
    if not (quantity > 0 and price > 0):
        return 0
    line = price * quantity
    if quantity >= BULK_QUANTITY_THRESHOLD:
        line -= line * BULK_DISCOUNT_RATE
    return line


def _apply_customer_discount(total, customer_type):
    """Застосувати знижку клієнта відповідно до типу та суми замовлення."""
    tier = CUSTOMER_DISCOUNTS.get(customer_type)
    if tier is None:
        return total
    if total > HIGH_TOTAL_THRESHOLD:
        return total - total * tier.above_high
    if total > MEDIUM_TOTAL_THRESHOLD:
        return total - total * tier.above_medium
    return total


def _apply_promo_code(total, promo_code):
    """Застосувати промокод, якщо він підтримується та відповідає умовам."""
    if promo_code == WELCOME_PROMO_CODE:
        return total - total * WELCOME_DISCOUNT_RATE
    if promo_code == SPRING_PROMO_CODE and total > SPRING_MIN_TOTAL:
        return total - SPRING_DISCOUNT_AMOUNT
    return total


def _calculate_delivery(total, region):
    """Визначити вартість доставки за регіоном і сумою після знижок."""
    rate = DELIVERY_RATES.get(region, DEFAULT_DELIVERY_RATE)
    return rate.above_threshold if total > DELIVERY_DISCOUNT_THRESHOLD else rate.up_to_threshold


def calculate_order_total(items, customer_type, promo_code, region):
    """Обчислити підсумкову вартість замовлення зі знижками, промокодом і доставкою."""
    total = 0
    for item in items:
        total += _calculate_line_total(item)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total += _calculate_delivery(total, region)
    return round(max(total, 0), 2)
