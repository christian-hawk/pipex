# Evexia Compass Backend

Backend API for Evexia Compass.
# Backend configuration

This backend loads non-secret configuration directly from environment variables and loads secrets from AWS Secrets Manager.

## Non-secret environment variables

These are read as-is from the environment:

- `CORS_ORIGINS`: Comma-separated list of allowed origins.
- `DATABASE_URL`: Full database URL if you use it directly.

Example:

```bash
export CORS_ORIGINS="https://app.example.com,https://admin.example.com"
export APP_ENV="dev"
```

## Secret environment variables

Secret values are stored in AWS Secrets Manager as a JSON object (string). The app fetches that JSON and then looks up specific keys based on env vars you provide.

### Secret source

By default, the app reads from this ARN:

- `arn:aws:secretsmanager:us-east-1:752995910791:secret:dev-evexia-secret-manager-ixEUNJ`

You can override the ARN by setting:

- `SECRETS_MANAGER_ARN`

### Secret key indirection (env vars vs secret keys)

For each secret, the **environment variable** does **not** hold the secret value. It holds the **key name** to look up in the Secrets Manager JSON.

Example Secrets Manager JSON:

```json
{
  "DATABASE_USERNAME": "username-example",
  "DATABASE_PASSWORD": "password-example",
  "APIGW_API_KEY": "key-example"
}
```

Example environment variables:

```bash
export SECRETS_MANAGER_ARN="arn:aws:secretsmanager:us-east-1:752995910791:secret:dev-evexia-secret-manager-ixEUNJ"
export DATABASE_USERNAME="DATABASE_USERNAME"
export DATABASE_PASSWORD="DATABASE_PASSWORD"
export APIGW_API_KEY="APIGW_API_KEY"
```

This means:

- `DATABASE_USERNAME` env var -> look up key `DATABASE_USERNAME` in the secret JSON
- `DATABASE_PASSWORD` env var -> look up key `DATABASE_PASSWORD` in the secret JSON
- `APIGW_API_KEY` env var -> look up key `APIGW_API_KEY` in the secret JSON

If you want different key names inside the secret JSON, set the env vars to those key names instead:

```bash
export DATABASE_USERNAME="dbUser"
export DATABASE_PASSWORD="dbPass"
export APIGW_API_KEY="apiKey"
```

## AWS permissions

The process running the backend must have permission to read the secret:

- `secretsmanager:GetSecretValue` on the configured ARN.

AWS credentials and region can be provided by the usual AWS environment variables or instance role.
