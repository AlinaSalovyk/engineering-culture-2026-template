"""Звіти за записами: зведення за статусами і експорт у CSV."""

import csv
import io
from collections import Counter
from pathlib import Path

from fastapi import APIRouter, HTTPException, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")
EXPORT_DIR = "exports"


def _as_row(item: Item) -> list[str]:
    return [str(item.id), item.title, item.status.value, item.created_at.isoformat()]


def build_csv(items: list[Item]) -> str:
    """Збирає CSV: рядок заголовків і по рядку на запис."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for item in items:
        writer.writerow(_as_row(item))
    return buffer.getvalue()


def _safe_export_path(filename: str) -> Path:
    """Повертає безпечний шлях усередині EXPORT_DIR або відхиляє обхід теки."""
    if not filename or "/" in filename or "\\" in filename or filename in {".", ".."}:
        raise HTTPException(status_code=400, detail="Некоректне ім’я файла для експорту")
    export_dir = Path(EXPORT_DIR).resolve()
    target = (export_dir / Path(filename).name).resolve()
    if target.parent != export_dir:
        raise HTTPException(status_code=400, detail="Некоректне ім’я файла для експорту")
    return target


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(filename: str = "items.csv") -> Response:
    """Віддає CSV і зберігає копію всередині теки експорту."""
    target = _safe_export_path(filename)
    content = build_csv(storage.list_all())
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return Response(content=content, media_type="text/csv")
