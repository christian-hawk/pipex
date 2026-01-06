data "aws_region" "current" {}

locals {
  enable_custom_domain = var.custom_domain_name != ""
  route_paths = distinct([
    for _, route in var.routes :
    route.path
  ])
  openapi_paths = {
    for path in local.route_paths :
    path => {
      for name, route in var.routes :
      lower(route.method) => {
        "x-amazon-apigateway-integration" = {
          type       = "aws_proxy"
          httpMethod = "POST"
          uri        = format("arn:aws:apigateway:%s:lambda:path/2015-03-31/functions/%s/invocations", data.aws_region.current.name, aws_lambda_function.route_handler[name].arn)
        }
      } if route.path == path
    }
  }
  openapi = {
    openapi = "3.0.1"
    info = {
      title   = "${var.environment}-${var.name}-api"
      version = "1.0"
    }
    paths = local.openapi_paths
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
