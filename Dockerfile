# Stage 1: Build Rust country lookup shared library
FROM rust:1-slim-bookworm AS rust-builder

WORKDIR /build/rust
COPY rust/Cargo.toml rust/Cargo.lock* ./
COPY rust/src ./src
RUN cargo build --release

# Stage 2: Python runtime
FROM python:3.10-slim-bookworm

ARG HF_MODEL_REPO="gourishankar023/finbert-freetext-ner-v4"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MODEL_PATH=/app/model \
    PATH="/app/.venv/bin:$PATH" \
    LD_LIBRARY_PATH="/usr/local/lib:$LD_LIBRARY_PATH"

WORKDIR /app

# Apply OS-level security updates and clean package caches
RUN apt-get update && apt-get upgrade -y \
    && apt-get autoremove -y \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Copy compiled Rust shared library from rust-builder stage into system library path
COPY --from=rust-builder /build/rust/target/release/libfinbert_lookup.so /usr/local/lib/libfinbert_lookup.so
RUN ldconfig

# Upgrade system python packaging dependencies to secure versions
RUN pip install --no-cache-dir --upgrade "wheel>=0.46.2" "jaraco.context>=6.1.0" "setuptools>=81.0.0"

# Copy uv binary directly from official image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Install locked dependencies deterministically with uv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-editable

# Download model weights into image
RUN hf download \
    "${HF_MODEL_REPO}" \
    --local-dir "${MODEL_PATH}"

# Copy application source code (excluded files handled by .dockerignore)
COPY . .

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]

