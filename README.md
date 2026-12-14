# Афіша подій

[![CI](https://github.com/AlinaSalovyk/engineering-culture-2026-template/actions/workflows/ci.yml/badge.svg)](https://github.com/AlinaSalovyk/engineering-culture-2026-template/actions/workflows/ci.yml)

## Призначення

Вебсервіс «Афіша подій» на FastAPI дозволяє публікувати анонси подій, переглядати список заходів із фільтрацією за статусом, пошуком за назвою, сортуванням і пагінацією, а також отримувати текстове зведення записів для внутрішньої розсилки. Сервіс створено для організаторів локальних подій і відвідувачів, яким потрібен простий HTTP API без зовнішньої бази даних. Усі події зберігаються в пам’яті процесу, а інтерфейс доступний через REST-ендпойнти та інтерактивну документацію OpenAPI.

## Вимоги

Для локального запуску й перевірки потрібні:

- Python 3.12 (`py -3.12` на Windows або `python3` на Linux / macOS / WSL; якщо встановлена інша версія 3.12+, попередньо створіть оточення вручну: `py -3 -m venv venv`)
- GNU `make`
- `git`
- Docker (для запуску готового релізного образу та `make build`)

### Альтернатива: GitHub Codespaces

Натисніть **Code -> Codespaces -> Create codespace on main** на GitHub — у браузері відкриється готове середовище з Python 3.12 і `make`.

## Запуск

Клонуйте репозиторій, створіть `.env` із шаблону й задайте обов’язкову змінну `APP_ENV=local` (без неї сервіс не стартує), після чого запустіть сервер:

```bash
git clone https://github.com/AlinaSalovyk/engineering-culture-2026-template.git
cd engineering-culture-2026-template
cp .env.example .env
```

У `.env` задайте щонайменше:

```env
APP_ENV=local
```

На Windows у PowerShell замість `cp` виконайте `Copy-Item .env.example .env`. Далі запустіть сервіс командою:

```bash
make run
```

Перший запуск створить віртуальне оточення (`venv/` на Windows або `.venv/` на Linux/WSL), встановить залежності й підніме сервер на `http://127.0.0.1:8000` (OpenAPI-документація доступна на `/docs`).

У другому вікні термінала перевірте, що сервіс живий:

```bash
curl http://127.0.0.1:8000/health
```

У Windows PowerShell використовуйте `curl.exe http://127.0.0.1:8000/health` або `Invoke-RestMethod http://127.0.0.1:8000/health` (бо `curl` без `.exe` там є аліасом `Invoke-WebRequest`).

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

### Доступні ендпойнти

- `GET /health` — перевірка живості сервісу та поточної версії
- `GET /items` — список подій (параметри `?status=new|in_progress|done`, `?q=текст`, `?sort=created_at|-created_at`, `?limit=20&offset=0`, максимум `limit=100`, заголовок `X-Total-Count`)
- `POST /items` — створення події (`title` 1–200 символів, `description` до 2000 символів, `status`)
- `GET /items/{item_id}` — отримання деталей події за ідентифікатором
- `GET /summary` — текстове зведення подій (потребує заголовка `X-Internal-Key`, що збігається з `INTERNAL_API_KEY`)

### Запуск з релізу

Щоб підняти актуальний реліз із реєстру GHCR без клонування репозиторію (починаючи з `v0.1.1`, обов’язково потрібно передавати змінну `APP_ENV`):

```bash
docker run --rm -p 8000:8000 -e APP_ENV=local ghcr.io/alinasalovyk/engineering-culture-2026-template:v0.1.1
```

Перевірка `http://127.0.0.1:8000/health` поверне `{"status":"ok","version":"0.1.1"}` (для стабільного відкату на `v0.1.0` без `APP_ENV` дивіться [docs/rollback.md](docs/rollback.md)).

## Конфігурація

Усі параметри читаються зі змінних оточення або локального файлу `.env` (ігнорується Git; у `.env.example` лежать лише ключі без значень).

| Змінна | Призначення | Значення за замовчуванням |
| --- | --- | --- |
| `APP_NAME` | Назва сервісу в заголовку OpenAPI | `Starter Service` |
| `APP_ENV` | Назва середовища (`local`, `production`) | **обов’язкова** (без значення не стартує) |
| `APP_HOST` | Хост, на якому слухає сервер | `127.0.0.1` |
| `APP_PORT` | Порт HTTP-сервера | `8000` |
| `APP_LOG_LEVEL` | Рівень логування `uvicorn` | `info` |
| `APP_RELOAD` | Автоперезапуск при зміні файлів (`1`/`true`/`yes`) | `0` |
| `INTERNAL_API_KEY` | Секретний ключ для заголовка `X-Internal-Key` на `GET /summary` | порожній рядок (`/summary` віддає `503`) |

У робочому коді, тестах і документації використовуються лише вигадані або синтетичні дані без реальних персональних відомостей.

## Тести

Для запуску тестів та перевірки стилю коду виконайте:

```bash
make test
make lint
```

- `make test` запускає `pytest` і виводить підсумок проходження всіх тестів (`58 passed` для тестів API та модуля `legacy/pricing.py`).
- `make lint` перевіряє форматування (`ruff format --check .`) та правила лінтера (`ruff check .`).

## Документація

- Сайт документації (GitHub Pages): https://alinasalovyk.github.io/engineering-culture-2026-template/
- Каталог документів проєкту: [docs/](docs/) ([головна сторінка](docs/index.md), [runbook](docs/runbook.md), [безпека сервісу](docs/security.md), [звіт про відкат](docs/rollback.md), [onboarding](docs/onboarding.md), рішення [ADR-0001](docs/adr/0001-code-style.md), [ADR-0002](docs/adr/0002-pricing-refactoring.md), [ADR-0003](docs/adr/0003-secret-key-rotation.md))
- Правила внеску й угода про процес: [CONTRIBUTING.md](CONTRIBUTING.md)
- Політика безпеки: [SECURITY.md](SECURITY.md)
