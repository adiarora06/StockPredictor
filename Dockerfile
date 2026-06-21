FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Install dependencies. For development you can mount the workspace to /app and
# use docker-compose to rebuild when pyproject changes.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml /app/
RUN pip install --upgrade pip
RUN pip install fastapi uvicorn[standard] httpx pydantic pydantic-settings python-dotenv numpy pandas

# Copy source
COPY . /app

EXPOSE 8080

CMD ["uvicorn", "openvc_ai.api.app:app", "--host", "0.0.0.0", "--port", "8080"]
