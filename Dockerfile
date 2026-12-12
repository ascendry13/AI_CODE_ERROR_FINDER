FROM python:3.10-slim

WORKDIR /app

# Install CPU-only PyTorch first to keep image size small on Hugging Face Spaces
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.3.1

COPY requirements.txt .
RUN pip install --no-cache-dir \
    transformers==4.41.2 \
    tokenizers==0.19.1 \
    sentencepiece \
    huggingface_hub \
    fastapi>=0.111.0 \
    "uvicorn[standard]>=0.30.0" \
    pydantic>=2.0.0

COPY core/ ./core/
COPY model/ ./model/
COPY backend/ ./backend/
COPY frontend/ ./frontend/

# Hugging Face Spaces runs as a non-root user (uid 1000) and exposes port 7860
RUN useradd -m -u 1000 user && chown -R user:user /app
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    HF_HOME=/home/user/.cache/huggingface \
    PORT=7860

EXPOSE 7860

CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "7860"]
