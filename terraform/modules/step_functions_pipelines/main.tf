locals {
  pipelines = {
    for pipeline in var.pipelines :
    pipeline.name => pipeline
  }
  lambdas = {
    for item in flatten([
      for pipeline in var.pipelines : [
        for lambda in pipeline.lambdas : {
          key   = "${pipeline.name}/${lambda.name}"
          value = merge(lambda, { pipeline_name = pipeline.name })
        }
      ]
    ]) : item.key => item.value
  }
  lambda_invoke_arns = {
    for pipeline_name, pipeline in local.pipelines :
    pipeline_name => distinct(flatten([
      for lambda_key, lambda in local.lambdas :
      lambda.pipeline_name == pipeline_name ? [
        aws_lambda_function.pipeline[lambda_key].arn,
        "${aws_lambda_function.pipeline[lambda_key].arn}:*"
      ] : []
    ]))
  }
  state_machine_policy_attachments = {
    for item in flatten([
      for pipeline_name in keys(local.pipelines) : [
        for policy_arn in var.state_machine_policy_arns : {
          key           = "${pipeline_name}|${policy_arn}"
          pipeline_name = pipeline_name
          policy_arn    = policy_arn
        }
      ]
    ]) : item.key => item
  }
}

data "archive_file" "lambda_zip" {
  for_each    = local.lambdas
  type        = "zip"
  source_file = try(each.value.source_path, null)
  source_dir  = try(each.value.source_dir, null)
  output_path = coalesce(
    try(each.value.output_path, null),
    "${path.module}/${replace(each.key, "/", "_")}.zip"
  )
}

resource "aws_iam_role" "lambda_exec" {
  name = "${var.environment}-${var.name}-sf-lambda-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Action    = "sts:AssumeRole",
      Effect    = "Allow",
      Principal = { Service = "lambda.amazonaws.com" }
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

resource "aws_lambda_function" "pipeline" {
  for_each         = local.lambdas
  function_name    = "${var.environment}-${var.name}-${each.value.pipeline_name}-${each.value.name}"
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

resource "aws_cloudwatch_log_group" "pipeline" {
  for_each = var.enable_logging ? local.pipelines : {}

  name              = "/aws/vendedlogs/states/${var.environment}-${var.name}-${each.key}"
  retention_in_days = var.log_retention_in_days
  tags              = merge(var.additional_tags, try(each.value.tags, {}))
}

resource "aws_iam_role" "step_functions" {
  for_each = local.pipelines

  name = "${var.environment}-${var.name}-${each.key}-sf-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Action    = "sts:AssumeRole",
      Effect    = "Allow",
      Principal = { Service = "states.amazonaws.com" }
    }]
  })
  tags = merge(var.additional_tags, try(each.value.tags, {}))
}

data "aws_iam_policy_document" "step_functions" {
  for_each = local.pipelines

  statement {
    effect    = "Allow"
    actions   = ["lambda:InvokeFunction"]
    resources = local.lambda_invoke_arns[each.key]
  }

  dynamic "statement" {
    for_each = var.enable_logging ? [1] : []
    content {
      effect = "Allow"
      actions = [
        "logs:CreateLogDelivery",
        "logs:GetLogDelivery",
        "logs:UpdateLogDelivery",
        "logs:DeleteLogDelivery",
        "logs:ListLogDeliveries",
        "logs:PutResourcePolicy",
        "logs:DescribeResourcePolicies",
        "logs:DescribeLogGroups"
      ]
      resources = ["*"]
    }
  }

  dynamic "statement" {
    for_each = var.tracing_enabled ? [1] : []
    content {
      effect    = "Allow"
      actions   = ["xray:PutTraceSegments", "xray:PutTelemetryRecords"]
      resources = ["*"]
    }
  }
}

resource "aws_iam_role_policy" "step_functions" {
  for_each = local.pipelines

  name   = "${var.environment}-${var.name}-${each.key}-sf-policy"
  role   = aws_iam_role.step_functions[each.key].id
  policy = data.aws_iam_policy_document.step_functions[each.key].json
}

resource "aws_iam_role_policy_attachment" "step_functions_extra" {
  for_each = local.state_machine_policy_attachments

  role       = aws_iam_role.step_functions[each.value.pipeline_name].name
  policy_arn = each.value.policy_arn
}

resource "aws_sfn_state_machine" "pipeline" {
  for_each = local.pipelines

  name     = "${var.environment}-${var.name}-${each.key}"
  role_arn = aws_iam_role.step_functions[each.key].arn
  type     = try(each.value.type, "STANDARD")

  definition = templatefile(
    each.value.definition_path,
    merge(
      {
        lambda_arns   = {
          for lambda_key, lambda in local.lambdas :
          lambda.name => aws_lambda_function.pipeline[lambda_key].arn
          if lambda.pipeline_name == each.key
        }
        environment   = var.environment
        name          = var.name
        pipeline_name = each.key
      },
      try(each.value.definition_template_vars, {})
    )
  )

  dynamic "logging_configuration" {
    for_each = var.enable_logging ? [1] : []
    content {
      log_destination        = "${aws_cloudwatch_log_group.pipeline[each.key].arn}:*"
      include_execution_data = var.include_execution_data
      level                  = var.log_level
    }
  }

  tracing_configuration {
    enabled = var.tracing_enabled
  }

  tags = merge(var.additional_tags, try(each.value.tags, {}))
}
