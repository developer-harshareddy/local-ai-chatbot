
# Python runtime
FROM python:3.12-slim

# Python environment settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Persistent AI model cache locations
ENV HF_HOME=/app/model_cache
ENV SENTENCE_TRANSFORMERS_HOME=/app/model_cache

# Application directory
WORKDIR /app

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential \
       curl \
    && rm -rf /var/lib/apt/lists/*

# Copy the original UTF-16 dependency lock file
COPY requirements-lock ./requirements-lock

# Convert the lock file to UTF-8 and remove the PyTorch pin.
RUN python -c "from pathlib import Path; p=Path('requirements-lock'); lines=p.read_text(encoding='utf-16').splitlines(); p.write_text('\n'.join(line for line in lines if not line.lower().startswith('torch==')) + '\n', encoding='utf-8')"

# Install CPU-only PyTorch first.
# --no-deps prevents pip from installing additional packages here.
RUN pip install --no-cache-dir \
    --index-url https://download.pytorch.org/whl/cpu \
    --no-deps \
    torch==2.15.0

# Install the remaining pinned application dependencies.
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements-lock

# Create a non-root application user.
# Prepare persistent storage directories.
RUN useradd --create-home --shell /usr/sbin/nologin appuser \
    && mkdir -p /app/chroma_db /app/model_cache \
    && chown -R appuser:appuser /app

# Copy application source code.
COPY . .

# Ensure application files belong to the non-root user.
RUN chown -R appuser:appuser /app

# Run as non-root user.
USER appuser

# FastAPI port
EXPOSE 8000

# Container health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=120s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=3)" || exit 1

# Start FastAPI
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
