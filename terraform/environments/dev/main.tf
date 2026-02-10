data "aws_caller_identity" "current" {}

module "vpc" {
  source = "../../modules/vpc"

  vpc_cidr           = var.vpc_cidr
  private_subnets    = var.private_subnets
  public_subnets     = var.public_subnets
  availability_zones = var.availability_zones
  region             = var.region
  environment        = var.environment
  name               = var.name
  nat_ha             = var.nat_ha
  additional_tags    = var.additional_tags
  endpoint_config = {
    s3 = {
      service_name  = "com.amazonaws.${var.region}.s3"
      endpoint_type = "Gateway"
    }
  }
}

module "acm" {
  source = "../../modules/acm"

  acm_domain_name = "*.onteammateai.com"
  environment     = var.environment
  name            = var.name
  additional_tags = var.additional_tags
}

module "acm_validation" {
  source                    = "../../modules/acm_validation"
  domain_validation_options = module.acm.domain_validation_options
  zone_id                   = "Z103878220CSPR27K8YKB"
  certificate_arn           = module.acm.certificate_arn
}

module "ecr" {
  source = "../../modules/ecr"

  scan_on_push = true
  repositories = ["evexia/app", "evexia/backend"]

  additional_tags = var.additional_tags
}


module "iam" {
  source = "../../modules/iam"

  minimum_password_length = 12
  openid_url              = "https://token.actions.githubusercontent.com"
  openid_audience_id      = "sts.amazonaws.com"
  open_id_thumbprint      = "d89e3bd43d5d909b47a18977aa9d5ce36cee184c"
  OIDC_audience           = "sts.amazonaws.com"
  github_org              = "TeammateAI"
  github_repos            = ["tai-evexia"]
}



module "security_groups" {
  source = "../../modules/security_group"

  vpc_id = module.vpc.vpc_id
  security_group = {
    "ecs_security_group" = {
      name        = "${var.environment}-${var.name}-ecs-sg"
      description = "ECS security group"
      ingress_rules = [
        {
          from_port   = 8000 # Backend Traffic
          to_port     = 8000
          protocol    = "tcp"
          cidr_blocks = [var.vpc_cidr]
        },
        {
          from_port   = 443 # Frontend Traffic
          to_port     = 443
          protocol    = "tcp"
          cidr_blocks = [var.vpc_cidr]
        }
      ]
      egress_rules = [
        {
          from_port   = 0
          to_port     = 0
          protocol    = "-1"
          cidr_blocks = ["0.0.0.0/0"]
        },
      ]
    },
    "rds_security_group" = {
      name        = "${var.environment}-${var.name}-rds-sg"
      description = "RDS security group"
      ingress_rules = [
        {
          from_port   = 5432
          to_port     = 5432
          protocol    = "tcp"
          cidr_blocks = [var.vpc_cidr] # VPC cidr
        },
        {
          from_port = 5432
          to_port   = 5432
          protocol  = "tcp"
          cidr_blocks = [
            "98.84.212.204/32", #old vpn ip
            "98.94.122.2/32"    #new vpn ip
          ]
        },
      ]
      egress_rules = [
        {
          from_port   = 80
          to_port     = 80
          protocol    = "tcp"
          cidr_blocks = ["0.0.0.0/0"] # For RDS Updates
        },
        {
          from_port   = 443
          to_port     = 443
          protocol    = "tcp"
          cidr_blocks = ["0.0.0.0/0"] # For RDS Updates
        },
      ]
    },
    "ecs_load_balancer_security_group" = {
      name        = "${var.environment}-${var.name}-ecs-alb-sg"
      description = "ECS ALB security group"
      ingress_rules = [
        {
          from_port   = 80
          to_port     = 80
          protocol    = "tcp"
          cidr_blocks = ["0.0.0.0/0"] # All HTTP
        },
        {
          from_port   = 443
          to_port     = 443
          protocol    = "tcp"
          cidr_blocks = ["0.0.0.0/0"] # All HTTPS
        }
      ]
      egress_rules = [
        {
          from_port   = 0
          to_port     = 0
          protocol    = "-1"
          cidr_blocks = ["0.0.0.0/0"]
        },
      ]
    },
    "ec2_security_group" = {
      name        = "${var.environment}-${var.name}-bastion-sg"
      description = "Amazon EC2 bastion security group"
      ingress_rules = [
        {
          from_port   = 22
          to_port     = 22
          protocol    = "tcp"
          cidr_blocks = ["0.0.0.0/0"] # SSH
        }
      ]
      egress_rules = [
        {
          from_port   = 0
          to_port     = 0
          protocol    = "-1"
          cidr_blocks = ["0.0.0.0/0"]
        },
      ]
    },
    "windows_security_group" = {
      name        = "${var.environment}-${var.name}-windows-sg"
      description = "Windows EC2 security group - RDP and SFTP"
      ingress_rules = [
        {
          from_port   = 3389
          to_port     = 3389
          protocol    = "tcp"
          cidr_blocks = ["0.0.0.0/0"] # RDP
        },
        {
          from_port   = 22
          to_port     = 22
          protocol    = "tcp"
          cidr_blocks = ["0.0.0.0/0"] # SFTP/SSH
        }
      ]
      egress_rules = [
        {
          from_port   = 0
          to_port     = 0
          protocol    = "-1"
          cidr_blocks = ["0.0.0.0/0"]
        },
      ]
    },
  }
  additional_tags = var.additional_tags
}


module "ec2_bastion" {
  source = "../../modules/ec2_bastion"

  region                 = var.region
  environment            = var.environment
  name                   = var.name
  subnet_id              = module.vpc.subnet_ids_public[0]
  vpc_security_group_ids = [module.security_groups.security_group_info["ec2_security_group"].id]
  ami_id                 = "ami-0c398cb65a93047f2"
  instance_type          = "t2.micro"
  volume_size            = 30
  route53_zone_name      = "onteammateai.com"
  route53_zone_id        = "Z103878220CSPR27K8YKB"

  # Add developers keys as needed for access to VPC resources through the bastion via SSH
  authorized_keys = [
    "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQC2a2IGeKpouphOLXuyhcxHgZ3q/5ONkaPlXtswAGXP+yqbn9NF3EzwG6pMO4vi34d4OvQATUwTlfa7aRB5s7zfYK7PfONu5PZd0HtaNuSrSLlB0+hvq8B4t96H0NMgOuW4+eKtUkaDy3jYPGFw1tTFmlRYrqFNobD7DroNcnVq5Y0X3jByeuxLDqCjG+H9gy6UxvRqQgplnsmeKI1vEAWe7QFiu5sN4AKXGLXRMSloJuW858U9+Y9SM+fnE2pv2kYNdd0CV5eLhydPm7zu2VbhNrZli3zIkfsT3vSfkvxC+I0acTbge49sk+HHzuOyhaBrVZ2G4E2CELzix2ofUGqD mohamedinjed.mansouri@infor.com",
  ]

  additional_tags = var.additional_tags
}

module "ec2_windows" {
  source = "../../modules/ec2_windows"

  environment            = var.environment
  name                   = var.name
  subnet_id              = module.vpc.subnet_ids_public[0]
  vpc_security_group_ids = [module.security_groups.security_group_info["windows_security_group"].id]
  instance_type          = "t3.medium"
  volume_size            = 50
  route53_zone_name      = "onteammateai.com"
  route53_zone_id        = "Z103878220CSPR27K8YKB"

  public_key = local.secrets["WINDOWS_PUBLIC_KEY"]

  additional_tags = var.additional_tags
}

module "s3" {
  source = "../../modules/s3"

  environment = var.environment
  name        = var.name
  buckets = {
    "evexia-documents" = {
      versioning = false
      public     = false
    }
  }
  additional_tags = var.additional_tags
}

# # module "ses" {
# #   source = "../../modules/ses"

# #   environment     = var.environment
# #   name            = var.name
# #   domain          =  "${var.environment}-${var.name}.onteammateai.com"
# #   route53_zone_id = "Z103878220CSPR27K8YKB"

# #   additional_tags = var.additional_tags
# # }

module "secret_manager" {
  source = "../../modules/secrets_manager"

  environment = var.environment
  region      = var.region
  name        = var.name

  recovery_window_in_days = 7
  policy = jsonencode({
    "Version" : "2012-10-17",
    "Statement" : [
      {
        "Effect" : "Allow",
        "Principal" : {
          "AWS" : "arn:aws:iam::${data.aws_caller_identity.current.id}:root"
        },
        "Action" : "secretsmanager:GetSecretValue",
        "Resource" : "*"
      }
    ]
  })

  additional_tags = var.additional_tags
}

data "aws_secretsmanager_secret_version" "secret_version" {
  secret_id = module.secret_manager.secret_id
}

# # data "aws_secretsmanager_secret_version" "smtp_creds_version" {
# #   secret_id = module.ses.smtp_secret_id
# # }

locals {
  secrets = jsondecode(data.aws_secretsmanager_secret_version.secret_version.secret_string)
  # smtp_creds  = jsondecode(data.aws_secretsmanager_secret_version.smtp_creds_version.secret_string)
}

module "rds" {
  source = "../../modules/rds"

  allocated_storage               = 20
  max_allocated_storage           = 80
  identifier                      = "${var.environment}-${var.name}-rds"
  storage_type                    = "gp3"
  engine                          = "postgres"
  engine_version                  = "18.1"
  instance_class                  = "db.t3.micro"
  db_name                         = var.name
  db_username                     = local.secrets["DATABASE_USERNAME"]
  db_password                     = local.secrets["DATABASE_PASSWORD"]
  parameter_group_name            = "default.postgres18"
  environment                     = var.environment
  name                            = var.name
  vpc_id                          = module.vpc.vpc_id
  subnet_ids                      = module.vpc.subnet_ids_private
  backup_window                   = "01:00-03:00"
  enabled_cloudwatch_logs_exports = ["postgresql", "upgrade"]
  backup_retention_period         = "7"
  cidr_block                      = var.vpc_cidr
  vpc_security_group_ids          = [module.security_groups.security_group_info["rds_security_group"].id]
  publicly_accessible             = false

  additional_tags = var.additional_tags
}





module "ecs" {
  source = "../../modules/ecs"

  subnet_ids_private      = module.vpc.subnet_ids_private
  public_subnet_ids       = module.vpc.subnet_ids_public
  security_group_id       = module.security_groups.security_group_info["ecs_security_group"].id
  vpc_id                  = module.vpc.vpc_id
  environment             = var.environment
  region                  = var.region
  name                    = var.name
  route53_zone_name       = "onteammateai.com"
  route53_zone_id         = "Z103878220CSPR27K8YKB"
  lb_internal             = false
  alb_tls_cert_arn        = module.acm.certificate_arn
  account_id              = data.aws_caller_identity.current.account_id
  log_retention_in_days   = 7
  env_in_header_condition = true
  idle_timeout            = 600
  vpc_cidr                = var.vpc_cidr
  secrets_manager_arn     = module.secret_manager.secret_arn
  # ALB Configurations
  alb_security_groups = [module.security_groups.security_group_info["ecs_load_balancer_security_group"].id]

  # One-off task for migrations
  init_containers = []

  # ECS Task & Service Configuration
  containers = [
    {
      name   = "backend"
      image  = "${data.aws_caller_identity.current.account_id}.dkr.ecr.${var.region}.amazonaws.com/evexia/backend:latest"
      cpu    = 512
      memory = 1024
      port   = 443
      environment = [
        { name = "ENV", value = "dev" },
        { name = "SECRET_MANAGER_ARN", value = module.secret_manager.secret_arn },
        { name = "PORT", value = "8000" },
        { name = "JWT_ALGORITHM", value = "HS256" },
        { name = "JWT_ACCESS_TOKEN_EXPIRES_MINUTES", value = "15" },
        { name = "JWT_REFRESH_TOKEN_EXPIRES_DAYS", value = "7" },
        { name = "CORS_ORIGINS", value = "https://${var.environment}-${var.name}-backend.onteammateai.com,https://${var.environment}-${var.name}-app.onteammateai.com,http://localhost:4200" },  #remove localhost in stagin and production
      ]
      port_mapping = [
        {
          containerPort = 443
          hostPort      = 443
        }
      ]
      log_stream_name      = "backend"
      health_check_path    = "/api/v1/health"
      enable_load_balancer = true
      use_https_tg         = true
      desired_count        = 1
    },
    {
      name        = "app"
      image       = "${data.aws_caller_identity.current.account_id}.dkr.ecr.${var.region}.amazonaws.com/evexia/app:latest"
      cpu         = 256
      memory      = 512
      port        = 443
      environment = []
      port_mapping = [
        {
          containerPort = 443
          hostPort      = 443
        }
      ]
      log_stream_name      = "app"
      health_check_path    = "/"
      enable_load_balancer = true
      use_https_tg         = true
      desired_count        = 1
    },
  ]
  additional_tags = var.additional_tags
}

module "shutdown_lambda" {
  source = "../../modules/hibernation_scheduler"

  name        = var.name
  environment = var.environment

  environment_variables = {
    ENVIRONMENT_NAME = var.environment
    SHUTDOWN_ECS     = "true"
    SHUTDOWN_RDS     = "true"
    SHUTDOWN_EC2     = "true"
    SHUTDOWN_EIPS    = "true"
    SHUTDOWN_NAT     = "true"
    SHUTDOWN_VPN     = "false"
    SHUTDOWN_ALB     = "true"

    R53_ZONE_ID        = "Z103878220CSPR27K8YKB"
    ECS_CLUSTER        = module.ecs.ecs_cluster_arn
    ECS_SERVICES       = join(",", module.ecs.ecs_service_names)
    RDS_INSTANCES      = module.rds.identifier
    EC2_INSTANCES      = module.ec2_bastion.bastion_instance_id
    EIP_ALLOCATION_IDS = join(",", concat([module.ec2_bastion.bastion_eip_allocation_id], module.vpc.nat_eip_allocation_ids))
    NAT_GATEWAY_IDS    = join(",", module.vpc.nat_gateway_ids)
    # VPN_ENDPOINT_IDS   = ""  # VPN disabled
    ALB_ARNs = module.ecs.alb_arn

  }

  shutdown_schedule_expression = "cron(0 0 * * ? *)"       # Every day at 00:00 UTC
  wakeup_schedule_expression   = "cron(0 9 ? * MON-FRI *)" # Only Monday to Friday at 09:00 UTC

  apigw_custom_domains = [
    for svc in module.ecs.ecs_service_names :
    "${var.environment}-${var.name}-${svc}.onteammateai.com"
  ]

  certificate_arn = module.acm.certificate_arn

  additional_tags = var.additional_tags
}

module "sqs" {
  source = "../../modules/sqs"
  region = var.region

  queues = {
    "dev-evexia-queue.fifo" = {
      fifo                        = true # optional; inferred from .fifo
      content_based_deduplication = true
      max_receive_count           = 7
      visibility_timeout_seconds  = 120
      dlq_suffix                  = "-dlq"
      tags                        = var.additional_tags
    }
  }
}

module "api_gateway_serverless" {
  source = "../../modules/apigw_serverless"

  name        = var.name
  environment = var.environment

  custom_domain_name = "${var.environment}-${var.name}-gw.onteammateai.com"
  certificate_arn    = module.acm.certificate_arn
  route53_zone_id    = "Z103878220CSPR27K8YKB"

  routes = {
    get_hello = {
      path               = "/hello"
      method             = "GET"
      lambda_source_path = "${path.root}/../../../lambdas/get_hello/lambda_function.py"
      environment_variables = {
        ROUTE_NAME = "get_hello"
        LOG_LEVEL  = "info"
        STATE_MACHINE_ARN = module.step_functions_pipelines.state_machine_arns["hello"]

      }
    }
    post_hello = {
      path               = "/hello"
      method             = "POST"
      lambda_source_path = "${path.root}/../../../lambdas/post_hello/lambda_function.py"
      environment_variables = {
        ROUTE_NAME = "post_hello"
        LOG_LEVEL  = "info"
      }
    }
  }

  api_key_required = true
  api_key_value    = local.secrets["APIGW_API_KEY"]

  usage_plan_throttle_rate_limit  = 10
  usage_plan_throttle_burst_limit = 20
  method_throttling_rate_limit    = 10
  method_throttling_burst_limit   = 20

  cors_enabled       = true
  cors_allow_origins = ["*"]
  cors_allow_headers = [
    "Content-Type",
    "X-Amz-Date",
    "Authorization",
    "X-Api-Key",
    "X-Amz-Security-Token",
  ]

  logging_level      = "INFO"
  data_trace_enabled = true
  metrics_enabled    = true

  additional_tags = var.additional_tags
}

module "step_functions_pipelines" {
  source = "../../modules/step_functions_pipelines"

  name        = var.name
  environment = var.environment

  pipelines = [
    {
      name            = "hello"
      definition_path = "${path.root}/../../../lambdas/step_functions/hello.asl.json"
      lambdas = [
        {
          name        = "state1"
          source_path = "${path.root}/../../../lambdas/state1/lambda_function.py"
          environment_variables = {
            ROUTE_NAME = "state1"
            LOG_LEVEL  = "info"
          }
        },
        {
          name        = "state2"
          source_path = "${path.root}/../../../lambdas/state1/lambda_function.py"
          environment_variables = {
            ROUTE_NAME = "state2"
            LOG_LEVEL  = "info"
          }
        }
      ]
    },
    {
      name            = "hello-inverted"
      definition_path = "${path.root}/../../../lambdas/step_functions/hello-inverted.asl.json"
      lambdas = [
        {
          name        = "state1"
          source_path = "${path.root}/../../../lambdas/state1/lambda_function.py"
          environment_variables = {
            ROUTE_NAME = "state1"
            LOG_LEVEL  = "info"
          }
        },
        {
          name        = "state2"
          source_path = "${path.root}/../../../lambdas/state1/lambda_function.py"
          environment_variables = {
            ROUTE_NAME = "state2"
            LOG_LEVEL  = "info"
          }
        }
      ]
    }
  ]

  additional_tags = var.additional_tags
}

module "rds_monitoring" {
  source = "../../modules/rds_monitoring"

  name        = var.name
  environment = var.environment
  region      = var.region

  db_instance_identifier = module.rds.identifier

  additional_tags = var.additional_tags
}

module "ecs_monitoring" {
  source = "../../modules/ecs_monitoring"

  name        = var.name
  environment = var.environment
  region      = var.region

  cluster_arn   = module.ecs.ecs_cluster_arn
  service_names = module.ecs.ecs_service_names
  alb_arn       = module.ecs.alb_arn
  log_group_name = module.ecs.log_group_name
  service_log_stream_prefixes = module.ecs.service_log_stream_prefixes

  enable_alb_widgets = true

  additional_tags = var.additional_tags
}
