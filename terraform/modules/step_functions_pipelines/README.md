# step_functions_pipelines

Provision Step Functions state machines alongside the Lambda functions they invoke.

## Usage

```hcl
module "step_functions_pipelines" {
  source = "../../modules/step_functions_pipelines"

  name        = var.name
  environment = var.environment

  pipelines = [
    {
      name            = "hello"
      definition_path = "${path.root}/step_functions/hello.asl.json"
      lambdas = [
        {
          name        = "state1"
          source_path = "${path.root}/../../../lambdas/state1/lambda_function.py"
        }
      ]
    }
  ]

  additional_tags = var.additional_tags
}
```

## Definition templating

`definition_path` is rendered with `templatefile`, so you can reference Lambda ARNs and common values:

```json
{
  "Comment": "Example pipeline",
  "StartAt": "PostHello",
  "States": {
    "PostHello": {
      "Type": "Task",
      "Resource": "${lambda_arns.post_hello}",
      "End": true
    }
  }
}
```

Template variables provided automatically:
- `lambda_arns` (map of lambda name to ARN for the pipeline)
- `environment`
- `name`
- `pipeline_name`