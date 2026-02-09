# Evexia Compass Backend

Backend API for Evexia Compass.

## Configuration

Configuration is split into two layers managed by `src/config/`:

| File | Purpose | Loaded by |
|------|---------|-----------|
| `.env` | App settings (non-secret) | `config/app.py` → `AppSettings` |
| `.env.secrets` | Secret values (local only) | `config/secrets.py` → `LocalSecretSettings` |
| AWS Secrets Manager | Secret values (non-local) | `config/secrets.py` → `_load_from_aws()` |

### Quick start (local)

```bash
cp .env.example .env
cp .env.secrets.example .env.secrets
# Edit .env.secrets with your local database credentials
```

### Development

```bash
poetry install                   # install dependencies
poetry run alembic upgrade head  # run migrations
python -m src.main               # start server at http://localhost:8000
poetry run pytest                # run tests
```

### `.env` variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `ENV` | yes | — | Environment name (`local`, `dev`, `staging`, `prod`) |
| `CORS_ORIGINS` | no | `""` | Comma-separated allowed origins |
| `DEBUG` | no | `false` | Enable debug mode |

### `.env.secrets` variables (local only)

When `ENV=local`, secrets are read directly from `.env.secrets`:

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | Full PostgreSQL connection string |
| `DATABASE_USERNAME` | Database username |
| `DATABASE_PASSWORD` | Database password |
| `APIGW_API_KEY` | API Gateway key |

### AWS Secrets Manager (non-local)

When `ENV` is anything other than `local`, secrets are fetched from AWS Secrets Manager.

The default ARN is configured in `config/secrets.py`. Override it with:

```bash
export SECRETS_MANAGER_ARN="arn:aws:secretsmanager:..."
```

Each env var (`DATABASE_URL`, `DATABASE_USERNAME`, etc.) holds the **key name** to look up inside the Secrets Manager JSON payload, not the value itself.

Required IAM permission: `secretsmanager:GetSecretValue` on the configured ARN.

## API

See [`docs/openapi.yml`](docs/openapi.yml) for the full endpoint specification.
