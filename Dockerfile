FROM python:3.13-slim

# Set strict isolated boundaries over runtime layers
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install native package system level architecture prerequisites
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Optimize Docker layer caching strategies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Drag pure workspace files matrix down inside container images
COPY . /app/

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]