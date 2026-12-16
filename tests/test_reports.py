from fastapi.testclient import TestClient

import app.reports as reports_module
from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_csv_returns_created_items(tmp_path, monkeypatch):
    storage.clear()
    export_dir = tmp_path / "exports"
    monkeypatch.setattr(reports_module, "EXPORT_DIR", str(export_dir))
    client.post("/items", json={"title": "Заявка, з комою"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "Заявка, з комою" in response.text
    assert (export_dir / "items.csv").is_file()


def test_export_csv_rejects_path_traversal(tmp_path, monkeypatch):
    storage.clear()
    export_dir = tmp_path / "exports"
    monkeypatch.setattr(reports_module, "EXPORT_DIR", str(export_dir))

    for bad_name in ("../escaped.csv", "nested/evil.csv", "..\\win.csv", ""):
        response = client.get("/reports/export.csv", params={"filename": bad_name})
        assert response.status_code == 400

    assert not (tmp_path / "escaped.csv").exists()
