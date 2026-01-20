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

variable "api_key_required" {
  description = "Whether API key authentication is required for all routes."
  type        = bool
  default     = false
}

variable "api_key_value" {
  description = "API key value to provision in API Gateway (leave empty to skip creation)."
  type        = string
  default     = ""
  sensitive   = true
}

variable "api_key_name" {
  description = "Name for the API Gateway API key."
  type        = string
  default     = ""
}

variable "api_key_header_name" {
  description = "Header name clients must use when sending the API key."
  type        = string
  default     = "x-api-key"
}

variable "usage_plan_name" {
  description = "Name for the API Gateway usage plan."
  type        = string
  default     = ""
}

variable "usage_plan_throttle_rate_limit" {
  description = "Steady-state requests per second for the usage plan (set with burst)."
  type        = number
  default     = null
  validation {
    condition = (
      (var.usage_plan_throttle_burst_limit == null && var.usage_plan_throttle_rate_limit == null) ||
      (var.usage_plan_throttle_burst_limit != null && var.usage_plan_throttle_rate_limit != null)
    )
    error_message = "usage_plan_throttle_burst_limit and usage_plan_throttle_rate_limit must be set together."
  }
}

variable "usage_plan_throttle_burst_limit" {
  description = "Burst requests allowed for the usage plan (set with rate)."
  type        = number
  default     = null
}

variable "usage_plan_quota_limit" {
  description = "Maximum requests per quota period for the usage plan."
  type        = number
  default     = null
  validation {
    condition     = var.usage_plan_quota_limit == null || var.usage_plan_quota_period != null
    error_message = "usage_plan_quota_period must be set when usage_plan_quota_limit is provided."
  }
}

variable "usage_plan_quota_offset" {
  description = "Offset for the usage plan quota counter."
  type        = number
  default     = null
}

variable "usage_plan_quota_period" {
  description = "Quota period for the usage plan (DAY, WEEK, or MONTH)."
  type        = string
  default     = null
}

variable "cors_enabled" {
  description = "Enable CORS preflight responses for all routes."
  type        = bool
  default     = false
}

variable "cors_allow_origins" {
  description = "Allowed origins for CORS."
  type        = list(string)
  default     = ["*"]
}

variable "cors_allow_headers" {
  description = "Allowed headers for CORS."
  type        = list(string)
  default     = [
    "Content-Type",
    "X-Amz-Date",
    "Authorization",
    "X-Api-Key",
    "X-Amz-Security-Token",
  ]
}

variable "cors_allow_methods" {
  description = "Allowed methods for CORS (leave empty to derive from routes)."
  type        = list(string)
  default     = []
}

variable "cors_expose_headers" {
  description = "Exposed headers for CORS."
  type        = list(string)
  default     = []
}

variable "cors_max_age" {
  description = "CORS max age in seconds."
  type        = number
  default     = 0
}

variable "cors_allow_credentials" {
  description = "Whether CORS allows credentials."
  type        = bool
  default     = false
}

variable "enable_cloudwatch_logs" {
  description = "Enable CloudWatch logging for the API Gateway stage."
  type        = bool
  default     = true
}

variable "enable_access_logs" {
  description = "Enable access logging for the API Gateway stage."
  type        = bool
  default     = true
}

variable "access_log_retention_in_days" {
  description = "Retention for API Gateway access logs."
  type        = number
  default     = 14
}

variable "access_log_format" {
  description = "Access log format for API Gateway stage."
  type        = string
  default     = "{\"requestId\":\"$context.requestId\",\"ip\":\"$context.identity.sourceIp\",\"requestTime\":\"$context.requestTime\",\"httpMethod\":\"$context.httpMethod\",\"resourcePath\":\"$context.resourcePath\",\"status\":\"$context.status\",\"responseLength\":\"$context.responseLength\",\"integrationLatency\":\"$context.integrationLatency\"}"
}

variable "metrics_enabled" {
  description = "Enable CloudWatch metrics for API Gateway methods."
  type        = bool
  default     = true
}

variable "logging_level" {
  description = "Execution logging level for API Gateway methods (OFF, ERROR, INFO)."
  type        = string
  default     = "INFO"
}

variable "data_trace_enabled" {
  description = "Enable full request/response data logging."
  type        = bool
  default     = false
}

variable "method_throttling_rate_limit" {
  description = "Steady-state requests per second for method throttling."
  type        = number
  default     = null
  validation {
    condition = (
      (var.method_throttling_burst_limit == null && var.method_throttling_rate_limit == null) ||
      (var.method_throttling_burst_limit != null && var.method_throttling_rate_limit != null)
    )
    error_message = "method_throttling_burst_limit and method_throttling_rate_limit must be set together."
  }
}

variable "method_throttling_burst_limit" {
  description = "Burst requests allowed for method throttling."
  type        = number
  default     = null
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
