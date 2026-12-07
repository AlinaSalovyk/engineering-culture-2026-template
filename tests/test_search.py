from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_matches_title_case_insensitively():
    storage.clear()
    client.post("/items", json={"title": "Джазовий вечір у парку"})
    client.post("/items", json={"title": "Виставка сучасної графіки"})

    response = client.get("/items", params={"q": "ДЖАЗ"})

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert titles == ["Джазовий вечір у парку"]


def test_search_matches_substring_in_different_cases():
    storage.clear()
    client.post("/items", json={"title": "Міський Jazz Fest"})
    client.post("/items", json={"title": "Вечірній кінопоказ"})

    response = client.get("/items", params={"q": "jazz"})

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert titles == ["Міський Jazz Fest"]


def test_empty_query_returns_all_items():
    storage.clear()
    client.post("/items", json={"title": "Концерт просто неба"})
    client.post("/items", json={"title": "Лекція про архітектуру"})

    response = client.get("/items", params={"q": ""})

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_whitespace_query_returns_all_items():
    storage.clear()
    client.post("/items", json={"title": "Концерт просто неба"})
    client.post("/items", json={"title": "Лекція про архітектуру"})

    response = client.get("/items", params={"q": "   "})

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_search_without_matches_returns_empty_list():
    storage.clear()
    client.post("/items", json={"title": "Концерт просто неба"})

    response = client.get("/items", params={"q": "театр"})

    assert response.status_code == 200
    assert response.json() == []
