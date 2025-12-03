# ---- Base image -------------------------------------------------
FROM python:3.11-slim-bookworm AS base

# Install OS dependencies (git, curl, build‑essential for torch)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git curl gcc g++ libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

# ---- Builder (install Python deps) -------------------------------
FROM base AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---- Runtime ----------------------------------------------------
FROM base
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY app ./app
COPY .env .   # optional – you can also mount it at runtime
EXPOSE 8000

# If you have an NVIDIA GPU, you can switch the base to
#   FROM nvidia/cuda:12.2.2-runtime-ubuntu22.04
# and keep the rest unchanged.

ENV PYTHONUNBUFFERED=1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
