"""UI-тесты, воспроизводящие найденные дефекты.

Каждый тест описывает ожидаемое корректное поведение. На текущей версии
приложения тесты должны падать: это подтверждает наличие дефектов.
"""

from __future__ import annotations

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.pages.shop_page import ShopPage, Tab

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


def test_main_page_is_available(driver, base_url: str) -> None:
    """Дымовой тест: приложение доступно и форма открывается."""
    driver.get(base_url)
    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//button[normalize-space(.)='Купить']")
        )
    )

    page = ShopPage(driver, base_url).open("buy")
    assert page.validation_messages() == []


def test_bug_01_invalid_card_number_is_rejected(driver, base_url: str) -> None:
    """BUG-01: номер с неверной контрольной суммой должен отклоняться."""
    page = ShopPage(driver, base_url).open("buy")
    fill_valid_form(page, card_number=INVALID_LUHN_CARD)
    page.submit()

    messages = page.wait_for_validation_messages()
    assert any("Неверный номер карты" in message for message in messages), (
        "BUG-01: поле «Номер карты» должно отклонять номер "
        "с неверной контрольной суммой. "
        f"Фактические ошибки валидации: {messages}"
    )


def test_bug_01_invalid_card_number_does_not_show_success(
    driver, base_url: str
) -> None:
    """BUG-01: после ошибки банка не должно быть уведомления об успехе."""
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


def test_bug_02_month_00_is_rejected(driver, base_url: str) -> None:
    """BUG-02: несуществующий месяц 00 должен отклоняться."""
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


def test_bug_03_cyrillic_holder_is_rejected(driver, base_url: str) -> None:
    """BUG-03: кириллица в поле «Владелец» должна отклоняться."""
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


def test_bug_04_sql_injection_holder_is_rejected(driver, base_url: str) -> None:
    """BUG-04: SQL-метасимволы в поле «Владелец» должны отклоняться."""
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


@pytest.mark.parametrize("tab", ["buy", "credit"], ids=["buy", "credit"])
def test_bug_05_declined_card_shows_error(
    driver, base_url: str, tab: Tab
) -> None:
    """BUG-05: отказ банка по карте 4442 должен показываться как ошибка."""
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
