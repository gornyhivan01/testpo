"""Общие фикстуры и диагностика для UI-тестов."""

from __future__ import annotations

import os
import re
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service


@pytest.fixture()
def base_url() -> str:
    """Адрес тестируемого стенда."""
    return os.getenv("BASE_URL", "http://localhost:8080")


@pytest.fixture()
def driver() -> webdriver.Chrome:
    """Создаёт и закрывает отдельный экземпляр Chrome для каждого теста."""
    options = webdriver.ChromeOptions()

    if os.getenv("HEADLESS", "1").lower() not in {"0", "false", "no"}:
        options.add_argument("--headless=new")

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--lang=ru-RU")
    options.page_load_strategy = "eager"

    chrome_bin = os.getenv("CHROME_BIN")
    if chrome_bin:
        options.binary_location = chrome_bin

    chromedriver_path = os.getenv("CHROMEDRIVER")
    service = (
        Service(executable_path=chromedriver_path)
        if chromedriver_path
        else Service()
    )

    instance = webdriver.Chrome(service=service, options=options)
    instance.set_window_size(1440, 1000)

    yield instance
    instance.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Сохраняет скриншот страницы при падении теста."""
    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or not report.failed:
        return

    instance = item.funcargs.get("driver")
    if instance is None:
        return

    artifacts = Path("artifacts")
    artifacts.mkdir(exist_ok=True)
    safe_name = re.sub(r"[^\w.-]+", "_", item.name).strip("_")
    screenshot = artifacts / f"{safe_name}.png"

    try:
        instance.save_screenshot(str(screenshot))
    except Exception:  # noqa: BLE001 - диагностика не должна маскировать падение теста
        pass
