# Use a lightweight Python base image.
FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable stdout/stderr logging.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container.
WORKDIR /app

# Copy dependency list first for better layer caching.
COPY requirements.txt /app/requirements.txt

# Install system build tools required for bcrypt and cryptography.
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential gcc libffi-dev \
    && pip install --no-cache-dir -r /app/requirements.txt \
    && apt-get purge -y --auto-remove build-essential gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy the FastAPI application code.
COPY app /app/app

# Expose the Uvicorn port.
EXPOSE 8000

# Start the FastAPI application with Uvicorn.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
