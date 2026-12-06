"""Page Object для формы оплаты сервиса «Марракэш»."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

Tab = Literal["buy", "credit"]
NotificationKind = Literal["error", "success", "other"]


@dataclass(frozen=True)
class Notification:
    """Видимое уведомление в правом нижнем углу страницы."""

    kind: NotificationKind
    text: str


class ShopPage:
    """Действия пользователя на страницах «Купить» и «Купить в кредит»."""

    def __init__(self, driver: WebDriver, base_url: str, timeout: float = 10.0) -> None:
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    def open(self, tab: Tab = "buy") -> "ShopPage":
        """Открывает главную страницу и переходит на нужную вкладку."""
        self.driver.get(self.base_url)

        button_text = "Купить" if tab == "buy" else "Купить в кредит"
        button = self.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, f"//button[normalize-space(.)='{button_text}']")
            )
        )
        button.click()

        self.wait.until(
            EC.visibility_of_element_located(self._input_locator("Номер карты"))
        )
        return self

    def fill_form(
        self,
        *,
        card_number: str,
        month: str,
        year: str,
        holder: str,
        cvc: str,
    ) -> "ShopPage":
        """Заполняет все поля формы оплаты."""
        self._set_input("Номер карты", card_number)
        self._set_input("Месяц", month)
        self._set_input("Год", year)
        self._set_input("Владелец", holder)
        self._set_input("CVC/CVV", cvc)
        return self

    def submit(self) -> "ShopPage":
        """Нажимает кнопку «Продолжить»."""
        button = self.wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//button[contains(normalize-space(.), 'Продолжить')]",
                )
            )
        )
        button.click()
        return self

    def validation_messages(self) -> list[str]:
        """Возвращает тексты видимых ошибок валидации полей."""
        return [
            element.text.strip()
            for element in self.driver.find_elements(By.CSS_SELECTOR, ".input__sub")
            if element.is_displayed() and element.text.strip()
        ]

    def wait_for_validation_messages(self, timeout: float = 3.0) -> list[str]:
        """Ждёт появления хотя бы одной ошибки валидации."""
        try:
            return WebDriverWait(self.driver, timeout).until(
                lambda _: self.validation_messages() or False
            )
        except TimeoutException:
            return []

    def wait_for_notifications(self, timeout: float | None = None) -> list[Notification]:
        """Ждёт появления хотя бы одного видимого уведомления."""
        try:
            return WebDriverWait(
                self.driver,
                timeout if timeout is not None else self.timeout,
            ).until(lambda _: self._visible_notifications() or False)
        except TimeoutException:
            return []

    def wait_for_success_notification(self, timeout: float = 2.0) -> bool:
        """Проверяет, появилось ли видимое уведомление об успехе."""
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda _: any(
                    item.kind == "success" for item in self._visible_notifications()
                )
                or False
            )
            return True
        except TimeoutException:
            return False

    def close_error_notification(self) -> None:
        """Закрывает уведомление об ошибке, чтобы увидеть следующий слой UI."""
        closer = self.wait.until(
            EC.presence_of_element_located(
                (
                    By.CSS_SELECTOR,
                    ".notification_status_error .notification__closer",
                )
            )
        )
        self.driver.execute_script("arguments[0].click();", closer)

    def _set_input(self, label: str, value: str) -> None:
        element = self.wait.until(
            EC.visibility_of_element_located(self._input_locator(label))
        )
        element.clear()
        element.send_keys(value)

    @staticmethod
    def _input_locator(label: str) -> tuple[str, str]:
        """Ищет input по подписи поля, не завязываясь на порядок элементов."""
        xpath = (
            "//span[contains(@class, 'input__top') "
            f"and normalize-space()='{label}']"
            "/ancestor::span["
            "contains(concat(' ', normalize-space(@class), ' '), ' input ')"
            "][1]//input"
        )
        return By.XPATH, xpath

    def _visible_notifications(self) -> list[Notification]:
        result: list[Notification] = []
        for element in self.driver.find_elements(By.CSS_SELECTOR, ".notification"):
            if not element.is_displayed():
                continue

            text = element.text.strip()
            if not text:
                continue

            classes = element.get_attribute("class") or ""
            if "notification_status_error" in classes:
                kind: NotificationKind = "error"
            elif "notification_status_ok" in classes:
                kind = "success"
            else:
                kind = "other"

            result.append(Notification(kind=kind, text=text))
        return result
