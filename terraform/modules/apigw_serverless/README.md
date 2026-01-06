# apigw_serverless

REST API Gateway with Lambda routes, driven by a routes map similar to Serverless Framework.

## Example (dev environment)

This uses the existing hello lambdas in `lambdas/`:

```hcl
module "api_gateway_serverless" {
  source = "../../modules/apigw_serverless"

  name        = var.name
  environment = var.environment

  custom_domain_name = "${var.environment}-${var.name}-gw.onteammateai.com"
  certificate_arn    = module.acm.certificate_arn
  route53_zone_id    = "Z103878220CSPR27K8YKB"
  stage_name         = "v1"

  routes = {
    get_hello = {
      path               = "/hello"
      method             = "GET"
      lambda_source_path = "${path.root}/../../../lambdas/get_hello/lambda_function.py"
      environment_variables = {
        ROUTE_NAME = "get_hello"
        LOG_LEVEL  = "info"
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

  additional_tags = var.additional_tags
}
```

## Testing

```bash
curl -i -X POST 'https://dev-evexia-gw.onteammateai.com/hello' \
  -H 'Content-Type: application/json' \
  -d '{"key": "value"}'
```

Expected response:
```json
{"message": "hello from POST", "received": "{\"key\": \"value\"}"}
```

```bash
curl -i -X GET 'https://dev-evexia-gw.onteammateai.com/hello'
```

Expected response:
```json
{"message": "hello from GET"}
```

## Packaging from a directory

Use `lambda_source_dir` and `lambda_output_path` for prebuilt artifacts:

```hcl
routes = {
  api_handler = {
    path               = "/"
    method             = "POST"
    lambda_source_dir  = "${path.module}/../../../ai-processors/dist/api_handler_package"
    lambda_output_path = "${path.module}/../../../ai-processors/dist/api_handler.zip"
  }
}
```
