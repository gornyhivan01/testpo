"""BUG-04: поле «Владелец» принимает SQL-инъекцию."""

from __future__ import annotations

from tests.helpers import fill_valid_form
from tests.pages.shop_page import ShopPage


def test_sql_injection_holder_is_rejected(driver, base_url: str) -> None:
    """SQL-метасимволы в поле «Владелец» должны отклоняться."""
    page = ShopPage(driver, base_url).open("buy")
    fill_valid_form(page, holder="admin' OR '1'='1")
    page.submit()

    messages = page.wait_for_validation_messages()
    assert any(
        "Неверный формат" in message or "латинские" in message
        for message in messages
    ), (
        "BUG-04: поле «Владелец» должно отклонять SQL-метасимволы. "
        f"Фактические ошибки валидации: {messages}"
    )
