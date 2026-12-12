from legacy.pricing import calculate_order_total


def test_empty_items_local_returns_zero():
    assert calculate_order_total([], "regular", None, "local") == 0.0


def test_zero_quantity_item_is_ignored():
    items = [{"price": 200, "quantity": 0}, {"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_negative_price_item_is_ignored():
    items = [{"price": -50, "quantity": 3}, {"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_negative_quantity_item_is_ignored():
    items = [{"price": 50, "quantity": -2}, {"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_single_item_quantity_one_has_no_bulk_discount():
    items = [{"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_nine_items_do_not_get_bulk_discount():
    items = [{"price": 10, "quantity": 9}]
    assert calculate_order_total(items, "regular", None, "local") == 90.0


def test_ten_items_get_five_percent_bulk_discount():
    items = [{"price": 10, "quantity": 10}]
    assert calculate_order_total(items, "regular", None, "local") == 95.0


def test_regular_at_500_gets_no_tier_discount():
    items = [{"price": 500, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 500.0


def test_regular_above_500_gets_five_percent_discount():
    items = [{"price": 600, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 570.0


def test_regular_at_1000_gets_five_percent_not_ten():
    items = [{"price": 1000, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 950.0


def test_regular_above_1000_gets_ten_percent_discount():
    items = [{"price": 1100, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 990.0


def test_vip_between_500_and_1000_gets_ten_percent_discount():
    items = [{"price": 600, "quantity": 1}]
    assert calculate_order_total(items, "vip", None, "local") == 540.0


def test_vip_at_1000_gets_ten_percent_not_fifteen():
    items = [{"price": 1000, "quantity": 1}]
    assert calculate_order_total(items, "vip", None, "local") == 900.0


def test_staff_between_500_and_1000_gets_fifteen_percent_discount():
    items = [{"price": 600, "quantity": 1}]
    assert calculate_order_total(items, "staff", None, "local") == 510.0


def test_staff_above_1000_gets_twenty_percent_discount():
    items = [{"price": 1200, "quantity": 1}]
    assert calculate_order_total(items, "staff", None, "local") == 960.0


def test_unknown_customer_type_gets_no_discount():
    items = [{"price": 1200, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "local") == 1200.0


def test_welcome_promo_applies_five_percent_discount():
    items = [{"price": 200, "quantity": 1}]
    assert calculate_order_total(items, "regular", "WELCOME", "local") == 190.0


def test_spring_promo_at_300_does_not_apply():
    items = [{"price": 300, "quantity": 1}]
    assert calculate_order_total(items, "regular", "SPRING", "local") == 300.0


def test_spring_promo_above_300_subtracts_fifty():
    items = [{"price": 400, "quantity": 1}]
    assert calculate_order_total(items, "regular", "SPRING", "local") == 350.0


def test_unknown_promo_code_is_ignored():
    items = [{"price": 400, "quantity": 1}]
    assert calculate_order_total(items, "regular", "INVALID", "local") == 400.0


def test_national_delivery_at_800_is_charged_60():
    items = [{"price": 800, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "national") == 860.0


def test_national_delivery_above_800_is_free():
    items = [{"price": 900, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "national") == 900.0


def test_international_delivery_at_800_is_150():
    items = [{"price": 800, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "international") == 950.0


def test_international_delivery_above_800_drops_to_100():
    items = [{"price": 900, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "international") == 1000.0


def test_delivery_uses_total_after_promo_discount():
    items = [{"price": 820, "quantity": 1}]
    assert calculate_order_total(items, "guest", "WELCOME", "national") == 839.0


def test_total_is_rounded_to_two_decimals():
    items = [{"price": 33.33, "quantity": 1}]
    assert calculate_order_total(items, "regular", "WELCOME", "local") == 31.66
