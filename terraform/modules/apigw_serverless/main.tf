data "aws_region" "current" {}

locals {
  enable_custom_domain = var.custom_domain_name != ""
  enable_api_key       = var.api_key_required && var.api_key_value != ""
  enable_method_settings = (
    var.metrics_enabled ||
    var.logging_level != "OFF" ||
    var.data_trace_enabled ||
    var.method_throttling_rate_limit != null ||
    var.method_throttling_burst_limit != null
  )
  cors_allow_origins = length(var.cors_allow_origins) > 0 ? var.cors_allow_origins : ["*"]
  cors_allow_headers = length(var.cors_allow_headers) > 0 ? var.cors_allow_headers : [
    "Content-Type",
    "X-Amz-Date",
    "Authorization",
    "X-Api-Key",
    "X-Amz-Security-Token",
  ]
  cors_allow_methods = length(var.cors_allow_methods) > 0 ? var.cors_allow_methods : distinct(concat(
    [for _, route in var.routes : upper(route.method)],
    ["OPTIONS"]
  ))
  cors_allow_origin_value  = join(",", local.cors_allow_origins)
  cors_allow_methods_value = join(",", local.cors_allow_methods)
  cors_allow_headers_value = join(",", local.cors_allow_headers)
  cors_expose_headers_value = join(",", var.cors_expose_headers)
  cors_response_headers = merge(
    {
      "Access-Control-Allow-Origin"  = { schema = { type = "string" } }
      "Access-Control-Allow-Methods" = { schema = { type = "string" } }
      "Access-Control-Allow-Headers" = { schema = { type = "string" } }
    },
    var.cors_allow_credentials ? {
      "Access-Control-Allow-Credentials" = { schema = { type = "string" } }
    } : {},
    length(var.cors_expose_headers) > 0 ? {
      "Access-Control-Expose-Headers" = { schema = { type = "string" } }
    } : {},
    var.cors_max_age > 0 ? {
      "Access-Control-Max-Age" = { schema = { type = "string" } }
    } : {}
  )
  cors_response_parameters = merge(
    {
      "method.response.header.Access-Control-Allow-Origin"  = "'${local.cors_allow_origin_value}'"
      "method.response.header.Access-Control-Allow-Methods" = "'${local.cors_allow_methods_value}'"
      "method.response.header.Access-Control-Allow-Headers" = "'${local.cors_allow_headers_value}'"
    },
    var.cors_allow_credentials ? {
      "method.response.header.Access-Control-Allow-Credentials" = "'true'"
    } : {},
    length(var.cors_expose_headers) > 0 ? {
      "method.response.header.Access-Control-Expose-Headers" = "'${local.cors_expose_headers_value}'"
    } : {},
    var.cors_max_age > 0 ? {
      "method.response.header.Access-Control-Max-Age" = "'${tostring(var.cors_max_age)}'"
    } : {}
  )
  cors_gateway_response_parameters = merge(
    {
      "gatewayresponse.header.Access-Control-Allow-Origin"  = "'${local.cors_allow_origin_value}'"
      "gatewayresponse.header.Access-Control-Allow-Methods" = "'${local.cors_allow_methods_value}'"
      "gatewayresponse.header.Access-Control-Allow-Headers" = "'${local.cors_allow_headers_value}'"
    },
    var.cors_allow_credentials ? {
      "gatewayresponse.header.Access-Control-Allow-Credentials" = "'true'"
    } : {},
    length(var.cors_expose_headers) > 0 ? {
      "gatewayresponse.header.Access-Control-Expose-Headers" = "'${local.cors_expose_headers_value}'"
    } : {},
    var.cors_max_age > 0 ? {
      "gatewayresponse.header.Access-Control-Max-Age" = "'${tostring(var.cors_max_age)}'"
    } : {}
  )
  cors_options = {
    summary = "CORS support"
    responses = {
      "200" = {
        description = "CORS response"
        headers     = local.cors_response_headers
      }
    }
    "x-amazon-apigateway-integration" = {
      type             = "mock"
      requestTemplates = { "application/json" = "{\"statusCode\": 200}" }
      responses = {
        default = {
          statusCode         = "200"
          responseParameters = local.cors_response_parameters
          responseTemplates  = { "application/json" = "{}" }
        }
      }
    }
  }
  api_key_name     = var.api_key_name != "" ? var.api_key_name : "${var.environment}-${var.name}-api-key"
  usage_plan_name  = var.usage_plan_name != "" ? var.usage_plan_name : "${var.environment}-${var.name}-usage-plan"
  route_paths = distinct([
    for _, route in var.routes :
    route.path
  ])
  api_key_method_overrides = merge(
    {},
    {
      for key, value in {
        security = [{ api_key = [] }]
        "x-amazon-apigateway-api-key-required" = true
      } : key => value if var.api_key_required
    }
  )
  openapi_paths = {
    for path in local.route_paths :
    path => {
      for name, route in var.routes :
      lower(route.method) => merge(
        {
          "x-amazon-apigateway-integration" = {
            type       = "aws_proxy"
            httpMethod = "POST"
            uri        = format("arn:aws:apigateway:%s:lambda:path/2015-03-31/functions/%s/invocations", data.aws_region.current.id, aws_lambda_function.route_handler[name].arn)
          }
        },
        local.api_key_method_overrides
      ) if route.path == path
    }
  }
  openapi_base = jsondecode(jsonencode({
    openapi = "3.0.1"
    info = {
      title   = "${var.environment}-${var.name}-api"
      version = "1.0"
    }
    paths = {
      for path, methods in local.openapi_paths :
      path => merge(
        methods,
        var.cors_enabled ? { options = local.cors_options } : {}
      )
    }
  }))
  api_key_openapi = merge(
    {},
    {
      for key, value in {
        components = {
          securitySchemes = {
            api_key = {
              type = "apiKey"
              name = var.api_key_header_name
              in   = "header"
            }
          }
        }
        "x-amazon-apigateway-api-key-source" = "HEADER"
      } : key => value if var.api_key_required
    }
  )
  openapi = merge(local.openapi_base, local.api_key_openapi)
  state_machine_arns = {
    for key, route in var.routes :
    key => try(route.environment_variables["STATE_MACHINE_ARN"], null)
    if try(route.environment_variables["STATE_MACHINE_ARN"], null) != null
  }
}

data "archive_file" "lambda_zip" {
  for_each    = var.routes
  type        = "zip"
  source_file = try(each.value.lambda_source_path, null)
  source_dir  = try(each.value.lambda_source_dir, null)
  output_path = coalesce(try(each.value.lambda_output_path, null), "${path.module}/${each.key}.zip")
}

resource "aws_iam_role" "lambda_exec" {
  name = "${var.environment}-${var.name}-api-lambda-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Action    = "sts:AssumeRole",
      Effect    = "Allow",
      Principal = {
        Service = "lambda.amazonaws.com"
      }
    }]
  })
  tags = var.additional_tags
}

resource "aws_iam_role_policy_attachment" "lambda_basic_exec" {
  role       = aws_iam_role.lambda_exec.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_role_policy_attachment" "lambda_extra" {
  for_each   = toset(var.lambda_policy_arns)
  role       = aws_iam_role.lambda_exec.name
  policy_arn = each.value
}

data "aws_iam_policy_document" "lambda_step_functions" {
  count = length(local.state_machine_arns) > 0 ? 1 : 0

  dynamic "statement" {
    for_each = local.state_machine_arns
    content {
      effect    = "Allow"
      actions   = ["states:StartExecution"]
      resources = [statement.value]
    }
  }
}

resource "aws_iam_role_policy" "lambda_step_functions" {
  count = length(local.state_machine_arns) > 0 ? 1 : 0

  name   = "${var.environment}-${var.name}-api-lambda-step-functions"
  role   = aws_iam_role.lambda_exec.id
  policy = data.aws_iam_policy_document.lambda_step_functions[0].json
}

resource "aws_lambda_function" "route_handler" {
  for_each         = var.routes
  function_name    = "${var.environment}-${var.name}-${each.key}"
  role             = aws_iam_role.lambda_exec.arn
  runtime          = each.value.runtime
  handler          = each.value.handler
  filename         = data.archive_file.lambda_zip[each.key].output_path
  source_code_hash = data.archive_file.lambda_zip[each.key].output_base64sha256
  timeout          = each.value.timeout
  memory_size      = each.value.memory_size

  environment {
    variables = merge(var.environment_variables, each.value.environment_variables)
  }

  tags = merge(var.additional_tags, each.value.tags)
}

resource "aws_api_gateway_rest_api" "api" {
  name = "${var.environment}-${var.name}-api"
  body = jsonencode(local.openapi)

  endpoint_configuration {
    types = ["REGIONAL"]
  }

  tags = var.additional_tags
}

resource "aws_api_gateway_deployment" "api" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  triggers = {
    redeploy = sha1(jsonencode(local.openapi))
  }
  lifecycle {
    create_before_destroy = true
  }
  depends_on = [aws_lambda_function.route_handler]
}

resource "aws_api_gateway_stage" "stage" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  deployment_id = aws_api_gateway_deployment.api.id
  stage_name    = var.stage_name
  tags          = var.additional_tags

  dynamic "access_log_settings" {
    for_each = var.enable_cloudwatch_logs && var.enable_access_logs ? [1] : []
    content {
      destination_arn = aws_cloudwatch_log_group.apigw_access[0].arn
      format          = var.access_log_format
    }
  }

  depends_on = [aws_api_gateway_account.cloudwatch]
}

resource "aws_lambda_permission" "api_gateway" {
  for_each      = aws_lambda_function.route_handler
  statement_id  = "AllowAPIGatewayInvoke-${each.key}"
  action        = "lambda:InvokeFunction"
  function_name = each.value.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_api_gateway_rest_api.api.execution_arn}/*/*"
}

resource "aws_api_gateway_domain_name" "custom" {
  count       = local.enable_custom_domain ? 1 : 0
  domain_name = var.custom_domain_name

  endpoint_configuration {
    types = ["REGIONAL"]
  }

  regional_certificate_arn = var.certificate_arn
  security_policy          = "TLS_1_2"
  tags                     = var.additional_tags
}

resource "aws_api_gateway_base_path_mapping" "custom" {
  count       = local.enable_custom_domain ? 1 : 0
  api_id      = aws_api_gateway_rest_api.api.id
  stage_name  = aws_api_gateway_stage.stage.stage_name
  domain_name = aws_api_gateway_domain_name.custom[0].domain_name
}

resource "aws_route53_record" "custom_domain" {
  provider = aws.main

  count   = local.enable_custom_domain && var.route53_zone_id != "" ? 1 : 0
  zone_id = var.route53_zone_id
  name    = var.custom_domain_name
  type    = "A"

  alias {
    name                   = aws_api_gateway_domain_name.custom[0].regional_domain_name
    zone_id                = aws_api_gateway_domain_name.custom[0].regional_zone_id
    evaluate_target_health = false
  }
}

resource "aws_cloudwatch_log_group" "apigw_access" {
  count = var.enable_cloudwatch_logs && var.enable_access_logs ? 1 : 0

  name              = "/aws/apigateway/${var.environment}-${var.name}-${var.stage_name}"
  retention_in_days = var.access_log_retention_in_days
  tags              = var.additional_tags
}

resource "aws_iam_role" "apigw_cloudwatch" {
  count = var.enable_cloudwatch_logs ? 1 : 0

  name = "${var.environment}-${var.name}-apigw-cw-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Effect = "Allow",
      Principal = {
        Service = "apigateway.amazonaws.com"
      },
      Action = "sts:AssumeRole"
    }]
  })
  tags = var.additional_tags
}

resource "aws_iam_role_policy_attachment" "apigw_cloudwatch" {
  count = var.enable_cloudwatch_logs ? 1 : 0

  role       = aws_iam_role.apigw_cloudwatch[0].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonAPIGatewayPushToCloudWatchLogs"
}

resource "aws_api_gateway_account" "cloudwatch" {
  count = var.enable_cloudwatch_logs ? 1 : 0

  cloudwatch_role_arn = aws_iam_role.apigw_cloudwatch[0].arn
}

resource "aws_api_gateway_method_settings" "global" {
  count = local.enable_method_settings ? 1 : 0

  rest_api_id = aws_api_gateway_rest_api.api.id
  stage_name  = aws_api_gateway_stage.stage.stage_name
  method_path = "*/*"

  settings {
    metrics_enabled        = var.metrics_enabled
    logging_level          = var.logging_level
    data_trace_enabled     = var.data_trace_enabled
    throttling_burst_limit = var.method_throttling_burst_limit
    throttling_rate_limit  = var.method_throttling_rate_limit
  }
}

resource "aws_api_gateway_gateway_response" "cors_4xx" {
  count = var.cors_enabled ? 1 : 0

  rest_api_id    = aws_api_gateway_rest_api.api.id
  response_type  = "DEFAULT_4XX"
  response_parameters = local.cors_gateway_response_parameters
}

resource "aws_api_gateway_gateway_response" "cors_5xx" {
  count = var.cors_enabled ? 1 : 0

  rest_api_id    = aws_api_gateway_rest_api.api.id
  response_type  = "DEFAULT_5XX"
  response_parameters = local.cors_gateway_response_parameters
}

resource "aws_api_gateway_api_key" "api_key" {
  count = local.enable_api_key ? 1 : 0

  name  = local.api_key_name
  value = var.api_key_value

  tags = var.additional_tags
}

resource "aws_api_gateway_usage_plan" "api_key" {
  count = local.enable_api_key ? 1 : 0

  name = local.usage_plan_name

  api_stages {
    api_id = aws_api_gateway_rest_api.api.id
    stage  = aws_api_gateway_stage.stage.stage_name
  }

  dynamic "throttle_settings" {
    for_each = var.usage_plan_throttle_rate_limit != null && var.usage_plan_throttle_burst_limit != null ? [1] : []
    content {
      rate_limit  = var.usage_plan_throttle_rate_limit
      burst_limit = var.usage_plan_throttle_burst_limit
    }
  }

  dynamic "quota_settings" {
    for_each = var.usage_plan_quota_limit != null ? [1] : []
    content {
      limit  = var.usage_plan_quota_limit
      offset = var.usage_plan_quota_offset
      period = var.usage_plan_quota_period
    }
  }

  tags = var.additional_tags
}

resource "aws_api_gateway_usage_plan_key" "api_key" {
  count = local.enable_api_key ? 1 : 0

  key_id        = aws_api_gateway_api_key.api_key[0].id
  key_type      = "API_KEY"
  usage_plan_id = aws_api_gateway_usage_plan.api_key[0].id
}
