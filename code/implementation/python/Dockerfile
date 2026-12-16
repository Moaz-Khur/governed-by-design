# Implementation & Operations Python services image. Build context: code/implementation
#   docker build -f python/Dockerfile -t ai-services:dev .
FROM python:3.12-slim
RUN useradd --uid 1000 --create-home app
WORKDIR /app
COPY python/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY python/ ./
COPY config/jurisdictions /config/jurisdiction
ENV JURISDICTION_CONFIG_DIR=/config/jurisdiction PYTHONUNBUFFERED=1
USER 1000
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
