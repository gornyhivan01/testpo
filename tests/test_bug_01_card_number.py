"""BUG-01: поле «Номер карты» принимает номер с неверной контрольной суммой."""

from __future__ import annotations

from tests.helpers import INVALID_LUHN_CARD, fill_valid_form
from tests.pages.shop_page import ShopPage


def test_invalid_card_number_is_rejected(driver, base_url: str) -> None:
    """Номер с неверной контрольной суммой должен отклоняться."""
    page = ShopPage(driver, base_url).open("buy")
    fill_valid_form(page, card_number=INVALID_LUHN_CARD)
    page.submit()

    messages = page.wait_for_validation_messages()
    assert any("Неверный номер карты" in message for message in messages), (
        "BUG-01: поле «Номер карты» должно отклонять номер "
        "с неверной контрольной суммой. "
        f"Фактические ошибки валидации: {messages}"
    )


def test_invalid_card_number_does_not_show_success(driver, base_url: str) -> None:
    """После ошибки банка не должно быть уведомления об успехе."""
    page = ShopPage(driver, base_url).open("buy")
    fill_valid_form(page, card_number=INVALID_LUHN_CARD)
    page.submit()

    notifications = page.wait_for_notifications(timeout=15)
    assert any(item.kind == "error" for item in notifications), (
        "BUG-01: ожидалась ошибка банка, но уведомление не появилось. "
        f"Фактические уведомления: {[item.text for item in notifications]}"
    )

    page.close_error_notification()
    assert not page.wait_for_success_notification(timeout=2), (
        "BUG-01: после ошибки банка появляется уведомление "
        "«Успешно. Операция одобрена Банком.»"
    )
