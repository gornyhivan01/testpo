"""Общие тестовые данные и вспомогательные функции."""

from __future__ import annotations

from tests.pages.shop_page import ShopPage

APPROVED_CARD = "4444 4444 4444 4441"
DECLINED_CARD = "4444 4444 4444 4442"
INVALID_LUHN_CARD = "1111 1111 1111 1111"

VALID_MONTH = "12"
VALID_YEAR = "30"
VALID_HOLDER = "IVAN IVANOV"
VALID_CVC = "123"


def fill_valid_form(page: ShopPage, **overrides: str) -> None:
    """Заполняет форму валидными данными с возможностью переопределения."""
    values: dict[str, str] = {
        "card_number": APPROVED_CARD,
        "month": VALID_MONTH,
        "year": VALID_YEAR,
        "holder": VALID_HOLDER,
        "cvc": VALID_CVC,
    }
    values.update(overrides)
    page.fill_form(**values)
