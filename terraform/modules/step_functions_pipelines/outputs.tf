output "state_machine_arns" {
  description = "Map of pipeline name to Step Functions state machine ARN."
  value = {
    for name, machine in aws_sfn_state_machine.pipeline :
    name => machine.arn
  }
}

output "lambda_arns" {
  description = "Map of pipeline name to lambda ARNs used by the pipeline."
  value = {
    for pipeline_name, pipeline in local.pipelines :
    pipeline_name => {
      for lambda_key, lambda in local.lambdas :
      lambda.name => aws_lambda_function.pipeline[lambda_key].arn
      if lambda.pipeline_name == pipeline_name
    }
  }
}
