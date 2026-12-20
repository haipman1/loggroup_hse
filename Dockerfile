FROM python:3.12-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    LOGGROUP_DATA_DIR=/data

WORKDIR /app
COPY pyproject.toml README.md requirements.lock ./
COPY src ./src
RUN apk upgrade --no-cache && pip install --no-cache-dir -r requirements.lock \
    && pip install --no-cache-dir --no-deps .

RUN adduser -D -u 10001 appuser \
    && mkdir -p /data/runs /data/comparisons /data/tmp \
    && chown -R appuser:appuser /app /data
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=20s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"

CMD ["uvicorn", "loggroup.api:app", "--host", "0.0.0.0", "--port", "8000"]
