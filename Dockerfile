FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1 VANI_DB=/data/vani.sqlite3 HOME=/home/vani
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libgomp1 && rm -rf /var/lib/apt/lists/* && useradd -m -u 10001 vani && mkdir /data && chown vani /data
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend backend
COPY src src
COPY datasets/processed/train.csv datasets/processed/train.csv
USER vani
EXPOSE 8000
CMD ["sh","-c","exec uvicorn backend.app:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log --limit-concurrency 32"]
