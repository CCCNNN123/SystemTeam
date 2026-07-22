FROM python:3.10-slim

ARG PIP_INDEX_URL=https://pypi.org/simple

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt -i ${PIP_INDEX_URL}

COPY . .

RUN mkdir -p /app/projects

EXPOSE 8000

CMD ["gunicorn", "--config", "gunicorn_config.py", "app:app"]
