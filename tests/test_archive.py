from fastapi.testclient import TestClient

from app.archive import WINDOW_SECONDS, RecentWindow, window
from app.main import app
from app.storage import storage

client = TestClient(app)


def test_window_returns_average_every_third_call():
    win = RecentWindow()
    assert win.observe(1) is None
    assert win.observe(2) is None
    assert win.observe(3) == 2.0


def test_window_rotates_cleanly_after_timeout_without_zero_division():
    win = RecentWindow()
    assert win.observe(10) is None
    assert win.observe(20) is None
    assert win.observe(30) == 20.0

    # Імітуємо сплив вікна (90+ секунд) без реального очікування.
    win._started -= WINDOW_SECONDS + 1
    assert win.observe(4) is None
    assert win.observe(6) is None
    assert win.observe(8) == 6.0


def test_items_endpoint_stays_healthy_after_window_rotation():
    storage.clear()
    window._started -= WINDOW_SECONDS + 1000
    for _ in range(9):
        response = client.get("/items")
        assert response.status_code == 200
