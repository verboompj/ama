FROM python:3.12.12-slim-bookworm AS runtime
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app DATA_DIR=/data
COPY src/requirements.txt src/requirements-lock.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY src/common /app/common
COPY src/scoring-adapter /app/service
# Mount the ML owner's reviewed bundle read-only at /opt/ama-ml to enable scoring.
# No missing ML source is silently substituted by an app-owned classifier.
ENV ML_SCORER_PATH=/opt/ama-ml/ml/scoring/score.py ML_SCHEMA_PATH=/opt/ama-ml/contracts/scoring/crop-score.v1.schema.json
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app:app", "--app-dir", "/app/service", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]

# Optional complete synthetic scoring image: default final build target.
# --target runtime produces the dependency-free UNKNOWN fallback image.
FROM runtime AS with-ml
USER 0:0
COPY src/scoring-adapter/requirements-ml.txt .
RUN pip install --no-cache-dir -r requirements-ml.txt
COPY ml/*.py /opt/ama-ml/ml/
COPY ml/scoring /opt/ama-ml/ml/scoring/
COPY ml/artifacts/candidate-v1 /opt/ama-ml/ml/artifacts/candidate-v1/
COPY contracts/scoring/crop-score.v1.schema.json /opt/ama-ml/contracts/scoring/crop-score.v1.schema.json
USER 10001:10001
