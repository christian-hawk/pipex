# tai-evexia

Infrastructure and application stack for Evexia.

## Services

- VPC: public/private subnets, NAT, routing.
- ECS: API and web app services behind an ALB.
- API Gateway (REST): serverless-style routes backed by Lambda.
- RDS: PostgreSQL.
- S3: documents bucket.
- SQS: FIFO queue + DLQ.
- Secrets Manager: application secrets.
- EC2 bastion: SSH access to private resources.
- Hibernation scheduler: Lambda-driven start/stop automation.

## Endpoints (dev)

- API Gateway (serverless): `https://dev-evexia-gw.onteammateai.com`
  - `GET /hello`
  - `POST /hello`
- ECS API service: `https://dev-evexia-api.onteammateai.com`
- ECS App service: `https://dev-evexia-app.onteammateai.com`
- Bastion host: `dev-evexia-bastion.onteammateai.com` (SSH)

## Notes

- Endpoints follow `${environment}-${name}-<service>.onteammateai.com`.
- RDS, S3, SQS, and Secrets Manager are internal and do not expose public HTTP endpoints.
