FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir fastapi==0.115.0 uvicorn[standard]==0.30.6

COPY app.py .

# NOTE: FLAG is injected at container spawn time by the backend
# (per-user HMAC). The previous static ENV has been removed so a stale
# default never leaks across users. See app.core.flag.mint_flag.
ENV PORT=7000

EXPOSE 7000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7000"]
