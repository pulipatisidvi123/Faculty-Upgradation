FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for build
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend codebase
COPY . .

# Create directory for uploads and ensure ML model training artifacts exist
RUN mkdir -p uploads ml

# Train the ML model pipeline during container build
RUN python -m backend.ml.model_training || python ml/model_training.py || true

EXPOSE 5000

ENV FLASK_APP=backend.app:create_app
ENV FLASK_ENV=production
ENV PYTHONUNBUFFERED=1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "3", "--timeout", "120", "backend.app:create_app()"]
