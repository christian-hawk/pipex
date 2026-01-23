FROM python:3.13-slim

WORKDIR /app

RUN apt-get update \
  && apt-get install -y --no-install-recommends nginx openssl \
  && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir poetry \
  && poetry config virtualenvs.create false

COPY backend/pyproject.toml backend/poetry.lock ./
RUN poetry install --only main --no-interaction --no-ansi --no-root

COPY backend/ .

RUN mkdir -p /etc/nginx/certs \
  && openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
    -subj "/C=US/ST=NA/L=NA/O=SelfSigned/OU=Dev/CN=localhost" \
    -keyout /etc/nginx/certs/selfsigned.key \
    -out /etc/nginx/certs/selfsigned.crt

COPY backend/nginx/default.conf /etc/nginx/conf.d/default.conf
COPY backend/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENV PYTHONPATH=/app

EXPOSE 443

ENTRYPOINT ["/entrypoint.sh"]
