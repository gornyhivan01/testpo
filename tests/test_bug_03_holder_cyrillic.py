"""BUG-03: поле «Владелец» принимает кириллицу."""

from __future__ import annotations

from tests.helpers import fill_valid_form
from tests.pages.shop_page import ShopPage


def test_cyrillic_holder_is_rejected(driver, base_url: str) -> None:
    """Кириллица в поле «Владелец» должна отклоняться."""
    page = ShopPage(driver, base_url).open("buy")
    fill_valid_form(page, holder="ИВАН ИВАНОВ")
    page.submit()

    messages = page.wait_for_validation_messages()
    assert any(
        "Неверный формат" in message or "латинские" in message
        for message in messages
    ), (
        "BUG-03: поле «Владелец» должно отклонять кириллицу. "
        f"Фактические ошибки валидации: {messages}"
    )
