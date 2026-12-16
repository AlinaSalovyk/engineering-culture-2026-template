from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_create_item_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422


def test_list_items_with_invalid_sort_returns_422():
    storage.clear()

    response = client.get("/items?sort=title")

    assert response.status_code == 422


def test_create_item_accepts_max_description_length():
    storage.clear()

    response = client.post(
        "/items",
        json={"title": "Подія", "description": "a" * 2000},
    )

    assert response.status_code == 201


def test_create_item_with_too_long_description_returns_422():
    storage.clear()

    response = client.post(
        "/items",
        json={"title": "Подія", "description": "a" * 2001},
    )

    assert response.status_code == 422


def test_delete_item_returns_204_and_removes_from_storage():
    storage.clear()
    created = client.post("/items", json={"title": "Скасована подія"}).json()
    item_id = created["id"]

    delete_response = client.delete(f"/items/{item_id}")
    assert delete_response.status_code == 204
    assert delete_response.content == b""

    assert client.get(f"/items/{item_id}").status_code == 404
    assert client.delete(f"/items/{item_id}").status_code == 404
    assert client.get("/items").json() == []


def test_delete_missing_item_returns_404():
    storage.clear()

    response = client.delete("/items/999")

    assert response.status_code == 404
