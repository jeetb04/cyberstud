FROM python:3.11-slim

WORKDIR /app

RUN useradd -m -r appuser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /data && chown -R appuser:appuser /app /data

USER appuser

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# UVICORN_WORKERS lets the prod compose layer scale workers per VPS size
# without rebuilding the image. Defaults to 1 (matches dev expectations).
# --proxy-headers + --forwarded-allow-ips trust the Caddy reverse proxy in
# front, so client IPs land correctly in audit logs.
ENV UVICORN_WORKERS=1
CMD uvicorn app.main:app \
    --host 0.0.0.0 --port 8000 \
    --workers ${UVICORN_WORKERS} \
    --proxy-headers --forwarded-allow-ips=*
