import json

def lambda_handler(event, context):
    body = event.get("body")
    print(f"Received body: {body}")
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps({
            "message": "hello from POST",
            "received": body
        })
    }
