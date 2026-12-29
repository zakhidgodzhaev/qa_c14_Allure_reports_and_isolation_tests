import json
import os
import pytest
import requests
import allure
from dotenv import load_dotenv
from api_client import CourierAPIClient
from models import CourierModel

load_dotenv()


@pytest.fixture(scope="session")
def client():
    base_url = os.getenv("API_BASE_URL", "http://127.0.0.1:5001/api")
    token = os.getenv("AUTH_TOKEN", "test_token_123")
    return CourierAPIClient(base_url, token)


@pytest.fixture
def new_courier_data(unique_courier_data):
    return {
        "first_name": "Мария",
        "last_name": "Сидорова",
        "phone": unique_courier_data["phone"]
    }


@pytest.mark.usefixtures("fake_server")
class TestCourierClient:

    # --- Позитивные тесты ---

    def test_get_courier_by_id(self, client, created_courier):
        """Получение курьера — проверка через pydantic-модель."""
        courier_id, courier_data = created_courier

        with allure.step(f"Получение курьера по ID {courier_id}"):
            allure.attach(
                f"GET {client.base_url}/couriers/{courier_id}",
                name="Запрос",
                attachment_type=allure.attachment_type.TEXT,
            )

            courier = client.get_courier_by_id(courier_id)

            allure.attach(
                json.dumps(courier, ensure_ascii=False, indent=2),
                name="Тело ответа",
                attachment_type=allure.attachment_type.JSON,
            )

        with allure.step("Проверка структуры ответа"):
            validated = CourierModel.model_validate(courier, strict=True)

        with allure.step("Проверка идентификатора и имени курьера"):
            assert validated.id == courier_id
            assert validated.first_name == courier_data["first_name"]

    def test_create_courier(self, client, new_courier_data, request):
        """Создание курьера — проверка через pydantic-модель."""
        with allure.step("Создание курьера через API"):
            allure.attach(
                json.dumps(new_courier_data, ensure_ascii=False, indent=2),
                name="Тело запроса",
                attachment_type=allure.attachment_type.JSON,
            )

            result = client.create_courier(new_courier_data)
            courier_id = result["id"]

            request.addfinalizer(
                lambda: client.delete_courier(courier_id)
            )

            allure.attach(
                json.dumps(result, ensure_ascii=False, indent=2),
                name="Тело ответа",
                attachment_type=allure.attachment_type.JSON,
            )

        with allure.step("Проверка структуры ответа"):
            validated = CourierModel.model_validate(result, strict=True)

        with allure.step("Проверка имени созданного курьера"):
            assert validated.first_name == "Мария"

    def test_update_courier(self, client, created_courier):
        """Обновление имени курьера."""
        with allure.step("Подготовка данных для обновления курьера"):
            courier_id, _ = created_courier
            payload = {"first_name": "Пётр"}

        with allure.step(f"Обновление курьера PATCH /couriers/{courier_id}"):
            allure.attach(
                json.dumps(payload, ensure_ascii=False, indent=2),
                name="Тело запроса",
                attachment_type=allure.attachment_type.JSON,
            )

            updated = client.update_courier(courier_id, payload)

            allure.attach(
                json.dumps(updated, ensure_ascii=False, indent=2),
                name="Тело ответа",
                attachment_type=allure.attachment_type.JSON,
            )

        with allure.step("Проверка обновлённого имени курьера"):
            assert updated["first_name"] == "Пётр"

    def test_delete_courier(self, client, unique_courier_data, request):
        """Удаление курьера и проверка, что он больше не доступен."""
        with allure.step("Создание курьера для проверки удаления"):
            allure.attach(
                json.dumps(unique_courier_data, ensure_ascii=False, indent=2),
                name="Тело запроса на создание",
                attachment_type=allure.attachment_type.JSON,
            )

            courier = client.create_courier(unique_courier_data)
            courier_id = courier["id"]
            deleted = False

            def cleanup():
                if not deleted:
                    client.delete_courier(courier_id)

            request.addfinalizer(cleanup)

            allure.attach(
                json.dumps(courier, ensure_ascii=False, indent=2),
                name="Ответ при создании",
                attachment_type=allure.attachment_type.JSON,
            )

        with allure.step(f"Удаление курьера с ID {courier_id}"):
            allure.attach(
                f"DELETE {client.base_url}/couriers/{courier_id}",
                name="Запрос на удаление",
                attachment_type=allure.attachment_type.TEXT,
            )

            result = client.delete_courier(courier_id)
            deleted = True

            allure.attach(
                "Пустое тело ответа" if result is None else str(result),
                name="Ответ на удаление",
                attachment_type=allure.attachment_type.TEXT,
            )

        with allure.step("Попытка получения удалённого курьера"):
            allure.attach(
                f"GET {client.base_url}/couriers/{courier_id}",
                name="Запрос на получение",
                attachment_type=allure.attachment_type.TEXT,
            )

            with pytest.raises(requests.exceptions.HTTPError) as exc_info:
                client.get_courier_by_id(courier_id)

            response = exc_info.value.response

            allure.attach(
                json.dumps(response.json(), ensure_ascii=False, indent=2),
                name=f"Тело ответа HTTP {response.status_code}",
                attachment_type=allure.attachment_type.JSON,
            )

        with allure.step("Проверка статуса 404 после удаления"):
            assert response.status_code == 404

    # --- Негативные тесты ---

    def test_create_courier_without_required_field(self, client):
        """Создание без first_name — ошибка 400."""
        with allure.step("Подготовка данных без обязательного поля first_name"):
            payload = {"last_name": "Безымянный"}

            allure.attach(
                json.dumps(payload, ensure_ascii=False, indent=2),
                name="Тело запроса",
                attachment_type=allure.attachment_type.JSON,
            )

        with allure.step("Попытка создания курьера без имени"):
            with pytest.raises(requests.exceptions.HTTPError) as exc_info:
                client.create_courier(payload)

            response = exc_info.value.response

            allure.attach(
                json.dumps(response.json(), ensure_ascii=False, indent=2),
                name=f"Тело ответа HTTP {response.status_code}",
                attachment_type=allure.attachment_type.JSON,
            )

        with allure.step("Проверка статуса 400 Bad Request"):
            assert response.status_code == 400

    def test_update_nonexistent_courier(self, client):
        """Обновление несуществующего курьера — ошибка 404."""
        with allure.step("Подготовка данных несуществующего курьера"):
            courier_id = 99999
            payload = {"first_name": "Призрак"}

            allure.attach(
                json.dumps(payload, ensure_ascii=False, indent=2),
                name="Тело запроса",
                attachment_type=allure.attachment_type.JSON,
            )

        with allure.step(f"Попытка обновления PATCH /couriers/{courier_id}"):
            with pytest.raises(requests.exceptions.HTTPError) as exc_info:
                client.update_courier(courier_id, payload)

            response = exc_info.value.response

            allure.attach(
                json.dumps(response.json(), ensure_ascii=False, indent=2),
                name=f"Тело ответа HTTP {response.status_code}",
                attachment_type=allure.attachment_type.JSON,
            )

        with allure.step("Проверка статуса 404 Not Found"):
            assert response.status_code == 404

    def test_connection_error(self, client, monkeypatch):
        """Проверка ошибки подключения к серверу."""

        def raise_connection_error(url, **kwargs):
            allure.attach(
                f"GET {url}",
                name="Запрос",
                attachment_type=allure.attachment_type.TEXT,
            )
            raise requests.exceptions.ConnectionError(
                "Сервис курьеров недоступен"
            )

        with allure.step("Имитация недоступности сервера"):
            monkeypatch.setattr(requests, "get", raise_connection_error)

        with allure.step("Проверка исключения ConnectionError"):
            with pytest.raises(
                requests.exceptions.ConnectionError,
                match="Сервис курьеров недоступен"
            ) as exc_info:
                client.get_courier_by_id(1)

            allure.attach(
                str(exc_info.value),
                name="Сообщение исключения",
                attachment_type=allure.attachment_type.TEXT,
            )


    def test_http_error(self, client):
        """Проверка HTTPError при получении несуществующего курьера."""

        courier_id = 0

        with allure.step("Подготовка запроса несуществующего курьера"):
            allure.attach(
                f"GET {client.base_url}/couriers/{courier_id}",
                name="Запрос",
                attachment_type=allure.attachment_type.TEXT,
            )

        with allure.step("Проверка исключения HTTPError"):
            with pytest.raises(
                requests.exceptions.HTTPError,
                match="404"
            ) as exc_info:
                client.get_courier_by_id(courier_id)

            response = exc_info.value.response

            allure.attach(
                str(exc_info.value),
                name="Сообщение исключения",
                attachment_type=allure.attachment_type.TEXT,
            )

            allure.attach(
                json.dumps(response.json(), ensure_ascii=False, indent=2),
                name="Тело ответа",
                attachment_type=allure.attachment_type.JSON,
            )

        with allure.step("Проверка HTTP-статуса 404"):
            assert response.status_code == 404
