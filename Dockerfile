FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 TZ=Asia/Jakarta PLAYWRIGHT_BROWSERS_PATH=/opt/browsers
WORKDIR /app
RUN pip install --no-cache-dir fastapi uvicorn playwright openpyxl==3.1.5 && python -m playwright install --with-deps chromium && chmod -R a+rX /opt/browsers && useradd -m runner
COPY app.py index.html ./
COPY nav ./nav
COPY flash ./flash
USER runner
CMD ["sh","-c","exec uvicorn app:app --host 0.0.0.0 --port ${PORT:-10000} --workers 1 --no-access-log"]
