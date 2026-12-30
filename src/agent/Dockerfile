FROM python:3.12.12-slim-bookworm
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY src/agent/definitions.py .
USER 10001:10001
# Definition export only. NOT an AKS-hosted agent runtime, no network/credential use.
CMD ["python", "definitions.py"]
