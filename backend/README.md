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

## Seed Data

The script `scripts/seed.py` populates `auth.users` and `external_data.*` tables with sample data for local development. It simulates the role of the Data Fetcher Step Function (TDD-001), which in production fetches from Orion, Redtail and Schwab.

```bash
poetry run python scripts/seed.py             # insert sample data
poetry run python scripts/seed.py --refresh   # simulate external source changes
poetry run python scripts/seed.py --reset     # remove all seed data
```

### What gets seeded

| Table | Records | Description |
|-------|---------|-------------|
| `auth.users` | 5 | 2 advisors, 1 ops, 1 admin, 1 viewer |
| `external_data.households` | 3 | Smith, Garcia, Williams |
| `external_data.persons` | 5 | 2 + 1 + 2 clients per household |
| `external_data.accounts` | 5 | Brokerage, IRA, 401k, Trust, Roth IRA |
| `external_data.meetings` | 3 | 1 per household (activities for compass creation) |
| Junction tables | 14 | household_members, meeting_participants, account_beneficiaries |

### Fixed UUIDs

All IDs are deterministic for easy manual testing:

| Entity | UUID pattern | Example |
|--------|-------------|---------|
| Users | `00000000-0000-4000-a000-00000000000{1-5}` | Sarah Johnson: `...a000-000000000001` |
| Households | `00000000-0000-4000-b000-00000000000{1-3}` | Smith: `...b000-000000000001` |
| Persons | `00000000-0000-4000-c000-00000000000{1-5}` | John Smith: `...c000-000000000001` |
| Accounts | `00000000-0000-4000-d000-00000000000{1-5}` | Joint Brokerage: `...d000-000000000001` |
| Meetings | `00000000-0000-4000-e000-00000000000{1-3}` | Smith meeting: `...e000-000000000001` |

### Demo flow

```bash
poetry run python scripts/seed.py                          # 1. populate
curl -X POST localhost:8000/api/v1/compass \
  -H "Content-Type: application/json" \
  -d '{"activityId":"00000000-0000-4000-e000-000000000001"}'  # 2. create compass
curl -X PATCH localhost:8000/api/v1/compass/{id} \
  -H "Content-Type: application/json" \
  -d '{"household":{"financialGoals":"Retire at 65"}}'        # 3. advisor edits
poetry run python scripts/seed.py --refresh                 # 4. simulate external changes
curl -X POST localhost:8000/api/v1/compass/{id}/refresh     # 5. detect diff
```

The `--refresh` flag changes: Smith `net_worth` (2.5M → 2.58M), Joint Brokerage `balance` (1.25M → 1.29M), Williams `risk_tolerance` (growth → aggressive), Margaret `vulnerability_flag` (true → false).

## API

See [`docs/openapi.yml`](docs/openapi.yml) for the full endpoint specification.
