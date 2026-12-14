import json
import logging
from datetime import datetime

from fastapi.testclient import TestClient

from app.main import app, logger
from app.observability import JsonFormatter, metrics
from app.storage import storage

client = TestClient(app)


def test_response_includes_unique_request_id():
    storage.clear()
    first = client.get("/health")
    second = client.get("/health")

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.headers.get("X-Request-ID")
    assert second.headers.get("X-Request-ID")
    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


def test_metrics_counts_all_statuses_and_only_5xx_errors():
    metrics.reset()
    storage.clear()

    client.get("/items")
    client.get("/items/999999")
    client.post("/items", json={"title": ""})

    payload = client.get("/metrics").json()
    assert payload["requests_total"] == 3
    assert payload["errors_total"] == 0
    assert payload["status_codes"]["200"] == 1
    assert payload["status_codes"]["404"] == 1
    assert payload["status_codes"]["422"] == 1
    assert isinstance(payload["duration_ms_p95"], float)


def test_structured_log_contains_required_json_fields(caplog):
    storage.clear()
    metrics.reset()
    logger.propagate = True
    try:
        with caplog.at_level(logging.INFO, logger="app"):
            response = client.get("/items/999999")
    finally:
        logger.propagate = False

    formatter = JsonFormatter()
    parsed = [json.loads(formatter.format(rec)) for rec in caplog.records if rec.name == "app"]
    req_logs = [entry for entry in parsed if entry.get("event") == "request"]
    assert len(req_logs) >= 1
    row = req_logs[0]
    for field in ("ts", "level", "event", "request_id", "method", "path", "status", "duration_ms"):
        assert field in row
    assert datetime.fromisoformat(row["ts"]).tzinfo is not None
    assert row["level"] == "warning"
    assert row["status"] == 404
    assert row["request_id"] == response.headers["X-Request-ID"]


def test_unhandled_exception_is_logged_as_500_and_counted(monkeypatch, caplog):
    storage.clear()
    metrics.reset()

    def boom():
        raise RuntimeError("simulated failure")

    monkeypatch.setattr(storage, "list_all", boom)
    unhandled_client = TestClient(app, raise_server_exceptions=False)
    logger.propagate = True
    try:
        with caplog.at_level(logging.INFO, logger="app"):
            response = unhandled_client.get("/items")
    finally:
        logger.propagate = False

    assert response.status_code == 500
    payload = client.get("/metrics").json()
    assert payload["errors_total"] == 1
    assert payload["status_codes"]["500"] == 1

    formatter = JsonFormatter()
    parsed = [json.loads(formatter.format(rec)) for rec in caplog.records if rec.name == "app"]
    err_logs = [
        entry for entry in parsed if entry.get("event") == "request" and entry.get("status") == 500
    ]
    assert len(err_logs) >= 1
    assert err_logs[0]["level"] == "error"
    assert err_logs[0]["error"] == "RuntimeError"
