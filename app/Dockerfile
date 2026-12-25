# syntax=docker/dockerfile:1

# --- Stage 1: Builder ---
FROM python:3.14-slim AS builder

WORKDIR /build

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt


# --- Stage 2: Runtime ---
FROM python:3.14-slim AS runtime

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

# Create a non-root user (never run containers as root!)
RUN groupadd --system appgroup && \
    useradd --system --gid appgroup --no-create-home appuser

# Copy ONLY the installed packages from Stage 1
COPY --from=builder /opt/venv /opt/venv

# Copy application code owned by our non-root user
COPY --chown=appuser:appgroup . .

USER appuser

EXPOSE 8000

# Container self-healthcheck using Python stdlib (no extra curl package needed)
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]