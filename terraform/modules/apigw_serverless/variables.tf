variable "name" {
  description = "Application name."
  type        = string
}

variable "environment" {
  description = "Environment name (e.g., dev, staging, prod)."
  type        = string
}

variable "routes" {
  description = <<EOT
Map of routes keyed by function name.
Options per route:
- path (string)                        required
- method (string)                      required
- lambda_source_path (string)          optional, path to handler file
- lambda_source_dir (string)           optional, path to source directory
- handler (string)                     default "lambda_function.lambda_handler"
- runtime (string)                     default "python3.11"
- timeout (number)                     default 30
- memory_size (number)                 default 128
- environment_variables (map(string))  default {}
- tags (map(string))                   default {}
- lambda_output_path (string)          optional, path to zip output
EOT
  type = map(object({
    path                  = string
    method                = string
    lambda_source_path    = optional(string)
    lambda_source_dir     = optional(string)
    handler               = optional(string, "lambda_function.lambda_handler")
    runtime               = optional(string, "python3.11")
    timeout               = optional(number, 30)
    memory_size           = optional(number, 128)
    environment_variables = optional(map(string), {})
    tags                  = optional(map(string), {})
    lambda_output_path    = optional(string)
  }))
  validation {
    condition = alltrue([
      for _, route in var.routes :
      (try(route.lambda_source_path, null) != null) != (try(route.lambda_source_dir, null) != null)
    ])
    error_message = "Each route must set exactly one of lambda_source_path or lambda_source_dir."
  }
}

variable "environment_variables" {
  description = "Global environment variables applied to all lambdas."
  type        = map(string)
  default     = {}
}

variable "custom_domain_name" {
  description = "Custom domain name for the API Gateway (leave empty to disable)."
  type        = string
  default     = ""
}

variable "route53_zone_id" {
  description = "Route53 hosted zone ID for creating the custom domain record (leave empty to disable)."
  type        = string
  default     = ""
}

variable "certificate_arn" {
  description = "ARN of the ACM certificate for the API Gateway custom domain."
  type        = string
  default     = ""
  validation {
    condition     = var.custom_domain_name == "" || var.certificate_arn != ""
    error_message = "certificate_arn must be set when custom_domain_name is provided."
  }
}

variable "stage_name" {
  description = "Stage name for the HTTP API."
  type        = string
  default     = "v1"
}

variable "lambda_policy_arns" {
  description = "Additional IAM policy ARNs to attach to the Lambda execution role."
  type        = list(string)
  default     = []
}

variable "package_depends_on" {
  description = "Resources that must be built before packaging lambda artifacts."
  type        = list(any)
  default     = []
}

variable "additional_tags" {
  description = "Additional tags to apply to the resources."
  type        = map(string)
  default     = {}
}
