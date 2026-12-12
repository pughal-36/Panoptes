FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PANOPTES_DATA_DIR=/app/data \
    PANOPTES_MODEL_DIR=/app/data/models

WORKDIR /app

# System libraries required by OpenCV headless and Pillow
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install CPU-only PyTorch wheels before backend requirements to avoid CUDA bloat
RUN pip install --upgrade pip && \
    pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN chmod +x /app/start.sh && mkdir -p /app/data/uploads /app/data/reports /app/data/tmp /app/data/models

EXPOSE 8000

CMD ["/app/start.sh"]
