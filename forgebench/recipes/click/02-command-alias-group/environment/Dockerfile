FROM python:3.12.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN git clone --filter=blob:none __REPOSITORY__ /app/click \
    && cd /app/click \
    && git checkout __BASE_COMMIT__ \
    && python -m pip install --no-cache-dir -e . pytest
ENV PYTHONPATH=/app/click/src
WORKDIR /app/click
