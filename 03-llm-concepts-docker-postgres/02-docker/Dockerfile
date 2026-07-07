# ---------------------------------------------------------------------------
# Multi-stage Dockerfile for a Python FastAPI app.
# Stage 1 ("builder") installs dependencies. Stage 2 (final) copies only what's
# needed, producing a smaller, cleaner image.
# ---------------------------------------------------------------------------

# ---------- Stage 1: builder ----------
FROM python:3.11-slim AS builder

# Don't write .pyc files and don't buffer stdout (better logs).
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies into a virtual environment we can copy later.
# Copying requirements first leverages Docker's layer cache: deps only reinstall
# when requirements.txt changes, not on every code edit.
COPY requirements.txt .
RUN python -m venv /opt/venv && \
    /opt/venv/bin/pip install --no-cache-dir --upgrade pip && \
    /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# ---------- Stage 2: final runtime image ----------
FROM python:3.11-slim AS final

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

# Create and use a non-root user for security.
RUN useradd --create-home appuser
WORKDIR /app

# Bring over the pre-built virtual environment from the builder stage.
COPY --from=builder /opt/venv /opt/venv

# Now copy the application code.
COPY app.py .

USER appuser

EXPOSE 8000

# Start the server. 0.0.0.0 makes it reachable from outside the container.
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
