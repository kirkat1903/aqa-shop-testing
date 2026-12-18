# AQA Shop — тестирование покупки тура

Учебная работа: ручное тестирование веб-сервиса покупки тура, оформление баг-репортов в GitHub Issues, автотесты **Python + Pytest + Selenium** (Page Object Model) и CI/CD через **GitHub Actions**.

## Подтверждённые дефекты

| Issue | Описание | Ожидаемый результат |
|---|---|---|
| [#1](https://github.com/kirkat1903/aqa-shop-testing/issues/1) | При оплате картой со статусом `DECLINED` отображается успех | Сообщение об отказе банка |
| [#2](https://github.com/kirkat1903/aqa-shop-testing/issues/2) | Цифры в поле «Владелец» принимаются как корректное имя | Ошибка валидации |
| [#3](https://github.com/kirkat1903/aqa-shop-testing/issues/3) | Месяц `00` принимается как корректный | Ошибка валидации |

Скриншоты приложены к соответствующим Issues. Расширенный журнал сценариев: [docs/MANUAL_TEST_CASES.md](docs/MANUAL_TEST_CASES.md).

## Состав проекта

- `docker-compose.yml` — MySQL, gate-simulator (Node.js), Java AQA Shop;
- `service/` — материалы преподавателя: `aqa-shop.jar`, `application.properties`, `gate-simulator/`, `INSTALL.md`;
- `pages/shop_page.py` — Page Object модели интерфейса;
- `tests/` — тесты Pytest и настройка Selenium WebDriver;
- `.github/workflows/ci.yml` — автоматический запуск тестов при `push`;
- `artifacts/screenshots/` — диагностические скриншоты при падении тестов (создаются автоматически).

В репозитории уже присутствует полный оригинальный комплект сервиса: JAR-файл и все файлы банковского эмулятора. Дополнительная ручная загрузка файлов не требуется.

## Требования

- Docker Desktop с Docker Compose;
- Python 3.11 или совместимая версия;
- Google Chrome или Chromium и доступ к Selenium Manager для установки соответствующего драйвера.

## Запуск приложения

```bash
docker compose up -d
docker compose ps
```

Откройте http://localhost:8080. Docker Compose поднимает базу MySQL (3306), gate-simulator (9999) и AQA Shop (8080). Начальная загрузка Node.js-зависимостей может занять некоторое время.

Проверить контейнеры при ошибке:

```bash
docker compose logs --tail=100
```

Остановить:

```bash
docker compose down
```

## Запуск автотестов

Установить зависимости:

```bash
python -m pip install -r requirements.txt
```

Запуск на поднятом сервисе:

```bash
python -m pytest -v
```

Указать иной адрес приложения при необходимости:

```bash
BASE_URL=http://localhost:8080 python -m pytest -v
```

По умолчанию браузер запускается без графического интерфейса. Для просмотра:

```bash
HEADLESS=0 python -m pytest -v
```

В Windows PowerShell задайте переменные с помощью `$env:HEADLESS = '0'` и `$env:BASE_URL = 'http://localhost:8080'`.

## Сценарии автотестов

| Тест | Ожидание |
|---|---|
| `test_approved_card_payment_smoke` | Успешная оплата одобренной картой — контрольный тест |
| `test_declined_card_must_show_bank_refusal` | Карта со статусом DECLINED должна получить отказ — Issue #1 |
| `test_numeric_cardholder_name_is_rejected` | Имя из цифр должно быть отклонено — Issue #2 |
| `test_zero_expiration_month_is_rejected` | Месяц 00 должен быть отклонён — Issue #3 |

**По заданию CI должен быть красным (failed) именно из-за дефектов.** Ожидается, что три регрессионных теста обнаружат ошибки и завершатся ошибкой AssertionError, а контрольный позитивный тест пройдёт. До фактического запуска в конкретной среде это ожидаемый, а не подтверждённый результат. Не следует намеренно ломать CI-конфигурацию, чтобы сделать его красным.

Скриншоты сохраняются при падении тестов в `artifacts/screenshots/`. Вместе с отчётом JUnit XML (`artifacts/junit.xml`) они загружаются в артефакт `selenium-test-results` в GitHub Actions.

## GitHub Actions

Workflow: [`.github/workflows/ci.yml`](.github/workflows/ci.yml). Запускается при каждом `push` и вручную с вкладки Actions → AQA Shop - UI regression tests → Run workflow.

Workflow: запускает Docker Compose, ждёт доступности приложения на порту 8080, запускает Selenium/Pytest, выгружает скриншоты падений и останавливает контейнеры.

## Тестовые карты

| Номер | Статус эмулятора |
|---|---|
| `4444 4444 4444 4441` | `APPROVED` |
| `4444 4444 4444 4442` | `DECLINED` |

В ходе воспроизведения использовался срок `12/27` (или `00/27` для Issue #3), CVC `123` и имя `IVAN IVANOV` (или `123456` для Issue #2). Автотесты автоматически выбирают год, следующий за текущим, чтобы контрольный сценарий не истёк со временем. Эти значения предназначены исключительно для учебного эмулятора.
