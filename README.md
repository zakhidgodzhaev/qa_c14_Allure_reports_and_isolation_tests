# API-тестирование сервиса курьеров

Проект содержит автоматизированные API-тесты сервиса курьеров.
Для тестирования используется локальный REST API на Flask.

## Используемые технологии

- Python 3.11+
- Pytest
- Requests
- Flask
- Pydantic 2
- Allure Report
- python-dotenv

## Структура проекта

| Файл | Назначение |
|---|---|
| api_client.py | API-клиент для работы с курьерами |
| fake_api.py | Локальный REST API |
| conftest.py | Фикстуры, подготовка и очистка данных, хук Allure |
| models.py | Pydantic-модель ответа |
| test_couriers.py | Автоматизированные тесты |
| requirements.txt | Зависимости проекта |
| pytest.ini | Настройки Pytest |
| .env.example | Пример переменных окружения |
| allure-generation.txt | Лог успешной генерации отчёта Allure |

## Установка и настройка

Для запуска необходим Python 3.11 или выше.

Команды для Windows PowerShell выполняются из корневой папки проекта.

### 1. Создание виртуального окружения

```powershell
python -m venv .venv
```

### 2. Установка зависимостей

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Настройка переменных окружения

Создайте файл .env на основе примера, если он ещё отсутствует.

```powershell
Copy-Item .env.example .env
```

Переменные окружения:

- API_BASE_URL — базовый адрес API.
- AUTH_TOKEN — токен авторизации.

Локальный сервер запускается автоматически через фикстуру fake_server.
Перед запуском убедитесь, что порт 5001 свободен.

## Запуск тестов

Запуск всех тестов:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Запуск отдельного теста:

```powershell
.\.venv\Scripts\python.exe -m pytest test_couriers.py::TestCourierClient::test_create_courier -v
```

## Формирование отчёта Allure

Для просмотра отчёта необходимо установить Java и Allure Commandline.

Запуск тестов со сбором результатов:

```powershell
.\.venv\Scripts\python.exe -m pytest -v --alluredir=allure-results/latest --clean-alluredir
```

Просмотр отчёта:

```powershell
allure serve allure-results/latest
```

Генерация HTML-отчёта:

```powershell
allure generate allure-results/latest --clean -o allure-report
```

Открытие сформированного отчёта:

```powershell
allure open allure-report
```

## Тестовые сценарии

| № | Сценарий | Ожидаемый результат |
|---|---|---|
| 1 | Получение курьера по ID | 200 |
| 2 | Создание курьера | 201 |
| 3 | Обновление курьера | 200 |
| 4 | Удаление курьера | 204, повторный GET возвращает 404 |
| 5 | Создание без обязательного поля | 400 |
| 6 | Обновление несуществующего курьера | 404 |
| 7 | Недоступность сервера | ConnectionError |
| 8 | Получение несуществующего курьера | HTTPError, 404 |

## Особенности реализации

- Каждый CRUD-тест использует собственные тестовые данные.
- Для курьеров генерируются случайные номера телефонов.
- Очистка данных выполняется через API с помощью yield и request.addfinalizer.
- Структура ответов при создании и получении курьера проверяется через CourierModel.model_validate().
- Значения полей проверяются отдельными assert.
- Исключения проверяются через pytest.raises().
- Метод raise_for_status() вызывается внутри API-клиента.
- Для имитации ошибки подключения используется monkeypatch.
- Тесты разделены на логические шаги Allure.
- К отчёту прикрепляются запросы и ответы сервера.
- При падении теста хук pytest_runtest_makereport автоматически прикрепляет доступные диагностические данные.

## Результаты контрольного запуска

- Всего тестов — 8.
- Успешно пройдено — 8.
- Ошибок — 0.
- Пропущено — 0.

[Лог генерации отчёта Allure](allure-generation.txt)
