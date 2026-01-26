import json
import os

import boto3


def lambda_handler(event, context):
    state_machine_arn = os.getenv("STATE_MACHINE_ARN")
    if not state_machine_arn:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "STATE_MACHINE_ARN is not set"}),
        }

    step_functions = boto3.client("stepfunctions")
    execution = step_functions.start_execution(
        stateMachineArn=state_machine_arn,
        input=json.dumps({"request": event}),
    )

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(
            {
                "message": "hello from GET",
                "execution_arn": execution.get("executionArn"),
                "start_date": execution.get("startDate").isoformat()
                if execution.get("startDate")
                else None,
            }
        ),
    }
