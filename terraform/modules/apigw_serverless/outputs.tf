output "api_id" {
  description = "ID of the REST API."
  value       = aws_api_gateway_rest_api.api.id
}

output "api_invoke_url" {
  description = "Invoke URL for the stage."
  value       = aws_api_gateway_stage.stage.invoke_url
}

output "api_execution_arn" {
  description = "Execution ARN for the API."
  value       = aws_api_gateway_rest_api.api.execution_arn
}

output "lambda_arns" {
  description = "ARNs for Lambda functions keyed by route name."
  value       = { for name, fn in aws_lambda_function.route_handler : name => fn.arn }
}

output "custom_domain_name" {
  description = "Custom domain name for the API (empty if disabled)."
  value       = local.enable_custom_domain ? aws_api_gateway_domain_name.custom[0].domain_name : ""
}

output "custom_domain_target" {
  description = "Target domain name for the custom domain (empty if disabled)."
  value       = local.enable_custom_domain ? aws_api_gateway_domain_name.custom[0].regional_domain_name : ""
}

output "custom_domain_hosted_zone_id" {
  description = "Hosted zone ID for the custom domain (empty if disabled)."
  value       = local.enable_custom_domain ? aws_api_gateway_domain_name.custom[0].regional_zone_id : ""
}
