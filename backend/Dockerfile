# =============================================================
# Stage 1: Builder (compile wheels into isolated venv)
# =============================================================
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /build

RUN apt-get update && apt-get upgrade -y && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip setuptools wheel \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# =============================================================
# Stage 2: Runtime (minimal, non-root)
# =============================================================
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

RUN apt-get update && apt-get upgrade -y && apt-get install -y --no-install-recommends \
    libpq5 \
    postgresql-client \
    redis-tools \
    netcat-openbsd \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root application user
RUN groupadd --gid 10001 appuser \
    && useradd --uid 10001 --gid appuser --shell /bin/sh --create-home appuser

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY --chown=appuser:appuser . /app

RUN chmod +x /app/docker-entrypoint.sh \
    && mkdir -p /app/staticfiles /app/media /app/celery-data \
    && chown -R appuser:appuser /app/staticfiles /app/media /app/celery-data

# DevSecOps: remove unnecessary production packaging tools.
RUN /opt/venv/bin/python -m pip check \
    && /opt/venv/bin/python -m pip uninstall -y pip \
    && /usr/local/bin/python -m pip uninstall -y pip \
    && /opt/venv/bin/python -c "import importlib.util; assert importlib.util.find_spec('pip') is None" \
    && /usr/local/bin/python -c "import importlib.util; assert importlib.util.find_spec('pip') is None"

USER appuser

EXPOSE 8000

# No image-level HTTP HEALTHCHECK because this image runs both `web` (HTTP)
# and non-HTTP Kafka/Celery/one-shot workers. Healthchecks are configured per
# service in docker-compose.yml (and in ALB target groups / ECS task definitions).

ENTRYPOINT ["/app/docker-entrypoint.sh"]
CMD ["web"]
