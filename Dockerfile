# Контейнерний образ сервісу «Афіша подій» на базі Python 3.12.

FROM python:3.12-slim

WORKDIR /app

# Конфігурація передається через змінні оточення; PYTHONPATH потрібен для пакета src/app,
# а APP_HOST=0.0.0.0 робить сервіс доступним ззовні контейнера.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності ставляться окремим шаром до копіювання src/, щоб зміни коду не перезбирали pip install.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Процес усередині контейнера працює від непривілейованого користувача app, а не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

EXPOSE 8000
CMD ["python", "-m", "app"]
