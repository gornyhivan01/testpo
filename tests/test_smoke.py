"""Дымовые проверки доступности приложения."""

from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.pages.shop_page import ShopPage


def test_main_page_is_available(driver, base_url: str) -> None:
    """Приложение доступно и форма оплаты открывается."""
    driver.get(base_url)
    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//button[normalize-space(.)='Купить']")
        )
    )

    page = ShopPage(driver, base_url).open("buy")
    assert page.validation_messages() == []
