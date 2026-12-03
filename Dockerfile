FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    JOURNAL_INSTANCE_PATH=/data

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# Same uid as `deploy` on the VPS, so the app can write to the mounted /data volume.
RUN useradd --system --no-create-home --uid 1001 app \
    && mkdir -p /data && chown app /data
USER app

EXPOSE 8000
# --preload creates the schema once in the master process, before the workers fork.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--preload", "--access-logfile", "-", "app:app"]
