# ============================================================
# Stage 1 – builder
# Install dependencies into a virtual-env so they can be
# copied cleanly without build tools into the final image.
# ============================================================
FROM python:3.12-slim AS builder

WORKDIR /build

# System build deps (compile asyncpg wheel)
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create venv
RUN python -m venv /build/venv
ENV PATH="/build/venv/bin:$PATH"

COPY backend/requirements.txt .
RUN pip install --upgrade pip \
 && pip install --no-cache-dir -r requirements.txt


# ============================================================
# Stage 2 – runtime (no build tools)
# ============================================================
FROM python:3.12-slim AS runtime

LABEL org.opencontainers.image.title="TicketDesk API" \
      org.opencontainers.image.source="https://github.com/YOUR-ORG/ticketdesk-poc"

WORKDIR /app

# Runtime system deps only
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpq5 \
        curl \
    && rm -rf /var/lib/apt/lists/*

# Copy venv from builder – no pip / gcc in final image
COPY --from=builder /build/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy application source
COPY backend/ .

# Non-root user (UID 1001 avoids conflicts with common system users)
RUN groupadd -g 1001 appgroup \
 && useradd -u 1001 -g appgroup -s /bin/sh -M appuser \
 && chown -R appuser:appgroup /app

USER appuser

# Port – matches ALB target group and ECS container definition
EXPOSE 8000

# Health check used by Docker and ECS before marking the task healthy
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Run database migrations then start the server.
# Using exec form to receive SIGTERM properly.
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1"]
