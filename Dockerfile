FROM python:3.11-slim

WORKDIR /app

# Install lightweight syntax validators (never executed on user code)
RUN apt-get update && apt-get install -y --no-install-recommends \
    nodejs \
    gcc \
    g++ \
    php-cli \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY static/ ./static/

RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

ENV PORT=8000
EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
