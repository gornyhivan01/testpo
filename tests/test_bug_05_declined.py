"""BUG-05: отказ банка отображается как успешная операция."""

from __future__ import annotations

import pytest

from tests.helpers import DECLINED_CARD, fill_valid_form
from tests.pages.shop_page import ShopPage, Tab


@pytest.mark.parametrize("tab", ["buy", "credit"], ids=["buy", "credit"])
def test_declined_card_shows_error(driver, base_url: str, tab: Tab) -> None:
    """Отказ банка по карте 4442 должен показываться как ошибка."""
    page = ShopPage(driver, base_url).open(tab)
    fill_valid_form(page, card_number=DECLINED_CARD)
    page.submit()

    notifications = page.wait_for_notifications(timeout=15)
    assert notifications, "BUG-05: уведомление о результате операции не появилось"
    assert any(item.kind == "error" for item in notifications), (
        "BUG-05: при статусе DECLINED должно отображаться уведомление "
        "«Ошибка! Банк отказал в проведении операции.». "
        f"Фактические уведомления: {[item.text for item in notifications]}"
    )
    assert not any(item.kind == "success" for item in notifications), (
        "BUG-05: при статусе DECLINED не должно быть уведомления об успехе. "
        f"Фактические уведомления: {[item.text for item in notifications]}"
    )
