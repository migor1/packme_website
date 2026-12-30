FROM python:3.12-slim

ARG APP_GIT_SHA=local

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_GIT_SHA=${APP_GIT_SHA}

WORKDIR /app

# Install runtime utilities (curl for container healthcheck)
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/requirements.txt

COPY backend/alembic.ini /app/alembic.ini
COPY backend/migrations /app/migrations
COPY backend/app /app/app

# Copy frontend assets so container can also serve static files directly if needed
COPY frontend /app/frontend

# Run as deterministic non-root UID 1000 so persistent host EBS mount (/mnt/pgdata/wardrobe_media) matches cleanly
RUN adduser --uid 1000 --disabled-password --gecos "" appuser \
    && mkdir -p /app/local_wardrobe_media \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -fsS http://127.0.0.1:8000/api/health || exit 1

CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'"]
