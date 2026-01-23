variable "name" {
  description = "Application name."
  type        = string
}

variable "environment" {
  description = "Environment name (e.g., dev, staging, prod)."
  type        = string
}

variable "pipelines" {
  description = <<EOT
List of Step Functions pipelines.
Each pipeline:
- name (string)                         required
- definition_path (string)              required, path to ASL JSON (templatefile-compatible)
- definition_template_vars (map(string)) optional, extra template vars
- type (string)                         default "STANDARD"
- tags (map(string))                    default {}
- lambdas (list(object))                required
  - name (string)                       required
  - source_path (string)                optional, path to handler file
  - source_dir (string)                 optional, path to source directory
  - handler (string)                    default "lambda_function.lambda_handler"
  - runtime (string)                    default "python3.11"
  - timeout (number)                    default 30
  - memory_size (number)                default 128
  - environment_variables (map(string)) default {}
  - tags (map(string))                  default {}
  - output_path (string)                optional, path to zip output
EOT
  type = list(object({
    name                     = string
    definition_path          = string
    definition_template_vars = optional(map(string), {})
    type                     = optional(string, "STANDARD")
    tags                     = optional(map(string), {})
    lambdas = list(object({
      name                  = string
      source_path           = optional(string)
      source_dir            = optional(string)
      handler               = optional(string, "lambda_function.lambda_handler")
      runtime               = optional(string, "python3.11")
      timeout               = optional(number, 30)
      memory_size           = optional(number, 128)
      environment_variables = optional(map(string), {})
      tags                  = optional(map(string), {})
      output_path           = optional(string)
    }))
  }))
  validation {
    condition = alltrue([
      for pipeline in var.pipelines : alltrue([
        for lambda in pipeline.lambdas :
        (try(lambda.source_path, null) != null) != (try(lambda.source_dir, null) != null)
      ])
    ])
    error_message = "Each lambda must set exactly one of source_path or source_dir."
  }
}

variable "environment_variables" {
  description = "Global environment variables applied to all lambdas."
  type        = map(string)
  default     = {}
}

variable "lambda_policy_arns" {
  description = "Additional IAM policy ARNs to attach to the Lambda execution role."
  type        = list(string)
  default     = []
}

variable "state_machine_policy_arns" {
  description = "Additional IAM policy ARNs to attach to each Step Functions execution role."
  type        = list(string)
  default     = []
}

variable "enable_logging" {
  description = "Enable Step Functions execution logging."
  type        = bool
  default     = true
}

variable "log_level" {
  description = "Step Functions logging level (ALL, ERROR, FATAL)."
  type        = string
  default     = "ALL"
}

variable "include_execution_data" {
  description = "Include execution data in Step Functions logs."
  type        = bool
  default     = true
}

variable "log_retention_in_days" {
  description = "Retention for Step Functions logs."
  type        = number
  default     = 14
}

variable "tracing_enabled" {
  description = "Enable X-Ray tracing for Step Functions."
  type        = bool
  default     = false
}

variable "additional_tags" {
  description = "Additional tags to apply to the resources."
  type        = map(string)
  default     = {}
}
