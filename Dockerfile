# ===========================================
# MCP CHATBOT BACKEND - PRODUCTION DOCKERFILE
# ===========================================
# Multi-stage build for Python FastAPI backend

# --- Stage 1: Builder ---
FROM python:3.11-slim-bookworm AS builder

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies for building
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        curl \
        wget \
        && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN playwright install --with-deps chromium

# --- Stage 2: Final ---
FROM python:3.11-slim-bookworm

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DISPLAY=:99

# Install runtime dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        xvfb \
        curl \
        wget \
        && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd --create-home --shell /bin/bash mcpuser

# Set working directory
WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.11 /usr/local/lib/python3.11
COPY --from=builder /usr/local/bin /usr/local/bin
COPY --from=builder /root/.cache/ms-playwright /home/mcpuser/.cache/ms-playwright

# Copy application code
COPY --chown=mcpuser:mcpuser . .

# Create necessary directories
RUN mkdir -p /app/images /app/tokens /app/test.db && \
    chown -R mcpuser:mcpuser /app

# Switch to non-root user
USER mcpuser

# Expose ports
EXPOSE 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8001/health || exit 1

# Start script with Xvfb for headless browser support
CMD ["sh", "-c", "Xvfb :99 -screen 0 1024x768x24 & python mcp_api_server.py"]
