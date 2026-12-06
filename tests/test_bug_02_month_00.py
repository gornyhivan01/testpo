"""BUG-02: поле «Месяц» принимает несуществующий месяц 00."""

from __future__ import annotations

from tests.helpers import fill_valid_form
from tests.pages.shop_page import ShopPage


def test_month_00_is_rejected(driver, base_url: str) -> None:
    """Несуществующий месяц 00 должен отклоняться."""
    page = ShopPage(driver, base_url).open("buy")
    fill_valid_form(page, month="00")
    page.submit()

    messages = page.wait_for_validation_messages()
    assert any(
        "Неверно указан срок действия карты" in message for message in messages
    ), (
        "BUG-02: месяц 00 должен отклоняться с ошибкой "
        "«Неверно указан срок действия карты». "
        f"Фактические ошибки валидации: {messages}"
    )
