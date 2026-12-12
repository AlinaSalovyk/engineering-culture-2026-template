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


def _calculate_line_total(item):
    """Calculate the total for a single valid order line, applying bulk discount."""
    quantity = item["quantity"]
    price = item["price"]
    if not (quantity > 0 and price > 0):
        return 0
    line = price * quantity
    if quantity >= BULK_QUANTITY_THRESHOLD:
        line -= line * BULK_DISCOUNT_RATE
    return line


def _apply_customer_discount(total, customer_type):
    """Apply tier discount based on customer type and order subtotal."""
    rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if rates is None:
        return total
    high_rate, medium_rate = rates
    if total > HIGH_TOTAL_THRESHOLD:
        return total - total * high_rate
    if total > MEDIUM_TOTAL_THRESHOLD:
        return total - total * medium_rate
    return total


def _apply_promo_code(total, promo_code):
    """Apply promotional discount if a supported promo code matches."""
    if promo_code == WELCOME_PROMO_CODE:
        return total - total * WELCOME_DISCOUNT_RATE
    if promo_code == SPRING_PROMO_CODE and total > SPRING_MIN_TOTAL:
        return total - SPRING_DISCOUNT_AMOUNT
    return total


def _calculate_delivery(total, region):
    """Determine delivery fee from destination region and discounted subtotal."""
    high_delivery, standard_delivery = DELIVERY_RATES.get(region, DEFAULT_DELIVERY_RATES)
    return high_delivery if total > FREE_DELIVERY_THRESHOLD else standard_delivery


def calculate_order_total(items, customer_type, promo_code, region):
    """Calculate final order total after bulk, customer, promo discounts, and delivery."""
    total = 0
    for item in items:
        total += _calculate_line_total(item)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total += _calculate_delivery(total, region)
    return round(max(total, 0), 2)
