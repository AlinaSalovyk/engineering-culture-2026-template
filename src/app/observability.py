"""Структуроване JSON-логування та лічильники метрик сервісу."""

from __future__ import annotations

import json
import logging
import math
import sys
import threading
from collections import deque
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

REQUEST_ID_CTX: ContextVar[str | None] = ContextVar("request_id", default=None)
MAX_DURATION_SAMPLES = 10_000


class JsonFormatter(logging.Formatter):
    """Форматер, що перетворює запис логу на один рядок JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": getattr(record, "event", record.getMessage()),
        }
        request_id = REQUEST_ID_CTX.get()
        if request_id is not None:
            payload["request_id"] = request_id
        fields = getattr(record, "fields", None)
        if isinstance(fields, dict):
            payload.update(fields)
        return json.dumps(payload, ensure_ascii=False)


def configure_logger(level_name: str = "info") -> logging.Logger:
    """Налаштовує JSON-логер `app` для виводу у stdout без дублювання."""
    logger = logging.getLogger("app")
    level = getattr(logging, level_name.upper(), logging.INFO)
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    logger.propagate = False
    return logger


def log_event(logger: logging.Logger, level: str, event: str, **fields: Any) -> None:
    """Пише структуровану подію з додатковими полями у JSON."""
    method = getattr(logger, level, logger.info)
    method(event, extra={"event": event, "fields": fields})


class MetricsStore:
    """Потокобезпечні лічильники запитів та p95-затримки в пам’яті процесу."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self._requests_total = 0
            self._errors_total = 0
            self._status_codes: dict[str, int] = {}
            self._durations_ms: deque[float] = deque(maxlen=MAX_DURATION_SAMPLES)

    def record(self, status: int, duration_ms: float) -> None:
        key = str(status)
        with self._lock:
            self._requests_total += 1
            if status >= 500:
                self._errors_total += 1
            self._status_codes[key] = self._status_codes.get(key, 0) + 1
            self._durations_ms.append(duration_ms)

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            if not self._durations_ms:
                p95 = 0.0
            else:
                ordered = sorted(self._durations_ms)
                index = min(len(ordered) - 1, math.ceil(0.95 * len(ordered)) - 1)
                p95 = round(ordered[index], 2)
            return {
                "requests_total": self._requests_total,
                "errors_total": self._errors_total,
                "status_codes": dict(sorted(self._status_codes.items())),
                "duration_ms_p95": p95,
            }


metrics = MetricsStore()
