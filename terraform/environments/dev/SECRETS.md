

Secrets Management Implementation 
=======================================================

Overview
--------

Secure secrets management has been implemented using **AWS Secrets Manager** with environment-specific secrets, IAM-controlled access, and Terraform-based retrieval. Secrets are **not hard-coded** and are injected securely into runtime configuration.

Secret
------

*   **Service:** AWS Secrets Manager
*   **Environment:** `dev`
*   **Secret ARN:**    `arn:aws:secretsmanager:us-east-1:752995910791:secret:dev-evexia-secret-manager-ixEUNJ`

Secrets can be viewed or updated via:

*   **AWS Console:** AWS Secrets Manager → Secrets → `dev-evexia-secret-manager`
*   **AWS CLI** (read-only example):

    ```
    aws secretsmanager describe-secret \
      --secret-id arn:aws:secretsmanager:us-east-1:752995910791:secret:dev-evexia-secret-manager-ixEUNJ \
      --region us-east-1```

Terraform Integration
---------------------

*   Secrets Manager is managed via a reusable Terraform module.
*   Latest secret version is fetched dynamically at deploy time.
*   Secrets are decoded and exposed only as runtime environment variables.

**Terraform source (dev environment):**  
[https://github.com/TeammateAI/tai-evexia/blob/dev/terraform/environments/dev/main.tf](https://github.com/TeammateAI/tai-evexia/blob/dev/terraform/environments/dev/main.tf)

    data "aws_secretsmanager_secret_version" "secret_version" {
      secret_id = module.secret_manager.secret_id
    }
    
    locals {
      secrets = jsondecode(data.aws_secretsmanager_secret_version.secret_version.secret_string)
    }

Runtime Environment Variables
-----------------------------

New environment variables are added **in Terraform**, not manually in ECS.

*   Location: ECS task definition container configuration in `terraform/environments/dev/main.tf`
*   Values are derived from AWS Secrets Manager at deploy time

**Example:**

    environment = [
      {
        name  = "DATABASE_URL"
        value = "postgresql://${local.secrets["DATABASE_USERNAME"]}:${local.secrets["DATABASE_PASSWORD"]}@${module.rds.rds_address}:5432/${module.rds.db_name}"
      },
      { name = "PORT", value = "8000" }
    ]

Security Notes
--------------

*   No secrets stored in source code or plaintext config
*   Secrets managed centrally via AWS Secrets Manager
*   IAM-controlled access
*   Environment-specific isolation (dev/staging/prod)
