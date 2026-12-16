"""HTTP-шар сервісу: основні ендпойнти, JSON-логування та метрики."""

import time
import uuid

from fastapi import FastAPI, HTTPException, Query, Request, Response

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.observability import REQUEST_ID_CTX, configure_logger, log_event, metrics
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

DEFAULT_PAGE_LIMIT = 20
MAX_PAGE_LIMIT = 100

logger = configure_logger(settings.log_level)
app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

log_event(
    logger,
    "info",
    "service.start",
    app_name=settings.app_name,
    app_env=settings.app_env,
)
app.include_router(summary_router)
app.include_router(reports_router)


def _level_for_status(status: int) -> str:
    if status >= 500:
        return "error"
    if status >= 400:
        return "warning"
    return "info"


@app.middleware("http")
async def request_observability_middleware(request: Request, call_next) -> Response:
    """Логує кожен HTTP-запит у JSON, рахує метрики та додає X-Request-ID."""
    request_id = uuid.uuid4().hex[:8]
    token = REQUEST_ID_CTX.set(request_id)
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.record(500, duration_ms)
        log_event(
            logger,
            "error",
            "request",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status=500,
            duration_ms=duration_ms,
            error=type(exc).__name__,
        )
        raise
    finally:
        REQUEST_ID_CTX.reset(token)

    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    status = response.status_code
    metrics.record(status, duration_ms)
    log_event(
        logger,
        _level_for_status(status),
        "request",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=status,
        duration_ms=duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def get_metrics() -> dict[str, object]:
    """Повертає поточні лічильники запитів, 5xx-помилок і p95-затримку."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    response: Response,
    status: ItemStatus | None = None,
    q: str | None = None,
    sort: str = "created_at",
    limit: int = Query(default=DEFAULT_PAGE_LIMIT, ge=0),
    offset: int = Query(default=0, ge=0),
) -> list[Item]:
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    query = (q or "").strip().casefold()
    if query:
        items = [item for item in items if query in item.title.casefold()]

    items = sorted(items, key=lambda item: item.created_at, reverse=newest_first)
    response.headers["X-Total-Count"] = str(len(items))
    effective_limit = min(limit, MAX_PAGE_LIMIT)
    return items[offset : offset + effective_limit]


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    log_event(logger, "info", "item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    log_event(logger, "info", "item.deleted", item_id=item_id)
    return Response(status_code=204)
