"""HTTP-шар сервісу: чотири ендпойнти і нічого зайвого."""

from fastapi import FastAPI, HTTPException, Query, Response

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.storage import storage
from app.summary import router as summary_router

DEFAULT_PAGE_LIMIT = 20
MAX_PAGE_LIMIT = 100

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

print(f"Стартує {settings.app_name}, оточення {settings.app_env}")
app.include_router(summary_router)


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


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
    print(f"Створено запис {item.id}")
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item
