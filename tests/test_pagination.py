from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_default_pagination_limits_to_20_and_sets_total_header():
    storage.clear()
    for index in range(25):
        client.post("/items", json={"title": f"Подія {index + 1}"})

    response = client.get("/items")

    assert response.status_code == 200
    assert len(response.json()) == 20
    assert response.headers["X-Total-Count"] == "25"


def test_limit_and_offset_return_requested_slice():
    storage.clear()
    for index in range(5):
        client.post("/items", json={"title": f"Захід {index + 1}"})

    response = client.get("/items", params={"limit": 2, "offset": 1})

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert titles == ["Захід 2", "Захід 3"]
    assert response.headers["X-Total-Count"] == "5"


def test_limit_above_100_is_capped_at_100():
    storage.clear()
    for index in range(105):
        client.post("/items", json={"title": f"Анонс {index + 1}"})

    response = client.get("/items", params={"limit": 500})

    assert response.status_code == 200
    assert len(response.json()) == 100
    assert response.headers["X-Total-Count"] == "105"


def test_negative_limit_returns_422():
    storage.clear()

    response = client.get("/items", params={"limit": -1})

    assert response.status_code == 422


def test_negative_offset_returns_422():
    storage.clear()

    response = client.get("/items", params={"offset": -1})

    assert response.status_code == 422


def test_pagination_total_count_respects_search_query():
    storage.clear()
    client.post("/items", json={"title": "Джаз у саду"})
    client.post("/items", json={"title": "Виставка живопису"})
    client.post("/items", json={"title": "Вечірній джаз"})

    response = client.get("/items", params={"q": "джаз", "limit": 1, "offset": 1})

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert titles == ["Вечірній джаз"]
    assert response.headers["X-Total-Count"] == "2"
