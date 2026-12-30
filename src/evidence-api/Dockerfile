FROM python:3.12.12-slim-bookworm
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app DATA_DIR=/data
COPY src/requirements.txt src/requirements-lock.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY src/common /app/common
COPY src/evidence-api /app/service
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app:app", "--app-dir", "/app/service", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
