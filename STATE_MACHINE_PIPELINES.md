# State Machine Pipelines + API Gateway

This repo uses Step Functions state machines to run multi-step workflows. API Gateway Lambdas act as thin entry points that *only* start pipeline executions, while the pipeline Lambdas do the real work.

## Folder layout

- `lambdas/`
  - **API Gateway Lambdas** (request handlers)
    - Example: `lambdas/get_hello/lambda_function.py`
    - These should *only* validate/shape input and start a state machine.
  - **Pipeline Lambdas** (workflow steps)
    - Example: `lambdas/state1/lambda_function.py`, `lambdas/state2/lambda_function.py`
  - **Step Functions definitions**
    - `lambdas/step_functions/*.asl.json`
    - ASL JSON files referenced by Terraform and rendered with `templatefile`.

## How Terraform wires things

Terraform provisions two sets of Lambdas:

1) **API Gateway Lambdas** via `modules/apigw_serverless`.
2) **Pipeline Lambdas + Step Functions** via `modules/step_functions_pipelines`.

Pipeline definitions live under `lambdas/step_functions/` and are referenced by the pipeline module. Each pipeline can declare its own list of Lambda steps.

### Environment variables and Step Functions ARN

For API Gateway routes that trigger a pipeline, the Lambda must receive a `STATE_MACHINE_ARN` environment variable. When this env var is present, the API Gateway Lambda role gets a restricted IAM policy allowing **only** `states:StartExecution` for that specific ARN.

Example (from `terraform/environments/dev/main.tf`):

```hcl
module "api_gateway_serverless" {
  source = "../../modules/apigw_serverless"

  name        = var.name
  environment = var.environment

  routes = {
    get_hello = {
      path               = "/hello"
      method             = "GET"
      lambda_source_path = "${path.root}/../../../lambdas/get_hello/lambda_function.py"
      environment_variables = {
        ROUTE_NAME        = "get_hello"
        LOG_LEVEL         = "info"
        STATE_MACHINE_ARN = module.step_functions_pipelines.state_machine_arns["hello"]
      }
    }
  }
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
        },
        {
          name        = "state2"
          source_path = "${path.root}/../../../lambdas/state2/lambda_function.py"
        }
      ]
    }
  ]
}
```

## Behavior expectations

- **API Gateway Lambdas** should not execute business logic. They should:
  - validate/normalize input
  - call `StartExecution` on the pipeline state machine
  - return the execution ARN (and optionally input metadata)

- **Pipeline Lambdas** should perform the actual work for each Step Function state.

## Notes on definition templating

ASL files are rendered with `templatefile`, and pipeline Lambdas are exposed as `${lambda_arns.<name>}` inside the definition. This keeps definitions clean and avoids hard-coding ARNs in JSON.
