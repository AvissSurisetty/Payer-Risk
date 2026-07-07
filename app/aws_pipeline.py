import os
import json
import boto3

USE_AWS_PIPELINE = os.getenv("USE_AWS_PIPELINE", "false").lower() == "true"
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
STEP_FUNCTION_ARN = os.getenv("STEP_FUNCTION_ARN")


def start_step_function_pipeline(claim):
    if not USE_AWS_PIPELINE:
        return None

    if not STEP_FUNCTION_ARN:
        raise ValueError("STEP_FUNCTION_ARN is not configured")

    client = boto3.client("stepfunctions", region_name=AWS_REGION)

    payload = {
        "claim": {
            "claim_id": claim.claim_id,
            "member_id": claim.member_id,
            "provider_id": claim.provider_id,
            "diagnosis_code": claim.diagnosis_code,
            "procedure_code": claim.procedure_code,
            "billed_amount": claim.billed_amount,
            "place_of_service": claim.place_of_service
        }
    }

    response = client.start_execution(
        stateMachineArn=STEP_FUNCTION_ARN,
        name=f"claim-{claim.claim_id}",
        input=json.dumps(payload)
    )

    return response["executionArn"]