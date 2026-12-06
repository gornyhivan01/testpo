# Автотесты сервиса «Марракэш»

Проект содержит UI-автотесты на **Pytest + Selenium**, которые воспроизводят
дефекты, найденные при ручном тестировании сервиса покупки туров.

Тесты описывают **ожидаемое корректное поведение**. На текущей версии
приложения они должны падать: это подтверждает наличие дефектов. По этой
причине сборка GitHub Actions намеренно завершается со статусом **failed**.

## Структура проекта

```text
.
├── .github/workflows/ci.yml       # CI: запуск тестов при push и pull request
├── tests/
│   ├── conftest.py                # фикстуры Chrome, BASE_URL, скриншоты падений
│   ├── helpers.py                 # общие данные и fill_valid_form()
│   ├── pages/shop_page.py         # Page Object формы оплаты
│   ├── test_smoke.py              # дымовая проверка доступности
│   ├── test_bug_01_card_number.py # BUG-01
│   ├── test_bug_02_month_00.py    # BUG-02
│   ├── test_bug_03_holder_cyrillic.py # BUG-03
│   ├── test_bug_04_holder_sql.py  # BUG-04
│   └── test_bug_05_declined.py    # BUG-05
├── pytest.ini
├── requirements.txt
├── docker-compose.yml             # приложение, MySQL и эмулятор платёжного шлюза
└── README.md
```

## Требования

- Docker и Docker Compose v2;
- Python 3.11+;
- Google Chrome или Chromium.

Selenium 4 умеет самостоятельно подобрать и скачать ChromeDriver через
Selenium Manager. В CI Chrome и ChromeDriver устанавливаются отдельным шагом.

## Запуск приложения

Из корня проекта:

```bash
docker compose up -d
```

Проверить, что приложение доступно:

```bash
curl -I http://localhost:8080/
```

Остановить стенд:

```bash
docker compose down -v
```

## Запуск автотестов

1. Создать виртуальное окружение и установить зависимости:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Запустить все тесты:

   ```bash
   pytest -v
   ```

3. Запустить отдельный тест или группу:

   ```bash
   pytest -v tests/test_bug_02_month_00.py
   pytest -v tests/test_bug_02_month_00.py::test_month_00_is_rejected
   pytest -v -k bug_05
   ```

Ожидаемый результат на текущей версии приложения:

```text
1 passed, 7 failed
```

Проходит только дымовой тест доступности приложения. Остальные тесты падают,
потому что дефекты ещё не исправлены.

## Переменные окружения

| Переменная | Назначение | Значение по умолчанию |
|---|---|---|
| `BASE_URL` | Адрес тестируемого стенда | `http://localhost:8080` |
| `HEADLESS` | Запуск Chrome без графического интерфейса | `1` |
| `CHROME_BIN` | Путь к бинарнику Chrome | определяется автоматически |
| `CHROMEDRIVER` | Путь к ChromeDriver | определяется автоматически |

Пример запуска с видимым окном браузера:

```bash
HEADLESS=0 pytest -v
```

## Покрытие дефектов

| Дефект | Файл и тест | Ожидаемое поведение | Текущий результат |
|---|---|---|---|
| BUG-01 | `test_bug_01_card_number.py::test_invalid_card_number_is_rejected` | Номер `1111 1111 1111 1111` отклоняется валидацией | **FAIL** |
| BUG-01 | `test_bug_01_card_number.py::test_invalid_card_number_does_not_show_success` | После ошибки банка нет уведомления об успехе | **FAIL** |
| BUG-02 | `test_bug_02_month_00.py::test_month_00_is_rejected` | Месяц `00` отклоняется | **FAIL** |
| BUG-03 | `test_bug_03_holder_cyrillic.py::test_cyrillic_holder_is_rejected` | Кириллица в поле «Владелец» отклоняется | **FAIL** |
| BUG-04 | `test_bug_04_holder_sql.py::test_sql_injection_holder_is_rejected` | SQL-метасимволы в поле «Владелец» отклоняются | **FAIL** |
| BUG-05 | `test_bug_05_declined.py::test_declined_card_shows_error[buy]` | Карта `4442` на вкладке «Купить» даёт ошибку банка | **FAIL** |
| BUG-05 | `test_bug_05_declined.py::test_declined_card_shows_error[credit]` | Карта `4442` на вкладке «Купить в кредит» даёт ошибку банка | **FAIL** |

Дымовой тест `test_main_page_is_available` проверяет, что приложение запущено
и форма оплаты открывается. Он должен проходить.

## CI в GitHub Actions

Workflow `.github/workflows/ci.yml` запускается при каждом `push` и
`pull_request` и выполняет шаги:

1. установка Python и зависимостей;
2. запуск `docker compose up -d`;
3. ожидание доступности `http://localhost:8080`;
4. установка Chrome и ChromeDriver;
5. запуск `pytest -v --tb=short`;
6. сохранение скриншотов упавших тестов в артефакт `ui-test-artifacts`;
7. вывод логов контейнеров и остановка стенда.

Шаг `Run UI tests` завершается с ошибкой, поэтому весь workflow получает
статус **failed**. Это ожидаемое поведение до исправления дефектов.

## Диагностика

- Скриншоты упавших тестов сохраняются в `artifacts/`.
- Логи приложения, MySQL и эмулятора шлюза доступны командой:

  ```bash
  docker compose logs --no-color
  ```

- Если Chrome не найден, укажите путь явно:

  ```bash
  CHROME_BIN=/usr/bin/google-chrome \
  CHROMEDRIVER=/usr/local/bin/chromedriver \
  pytest -v
  ```
