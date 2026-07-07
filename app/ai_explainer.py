import os
import json
import boto3

USE_BEDROCK = os.getenv("USE_BEDROCK", "false").lower() == "true"
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
BEDROCK_MODEL_ID = os.getenv(
    "BEDROCK_MODEL_ID",
    "anthropic.claude-3-haiku-20240307-v1:0"
)


def generate_ai_explanation(claim, risk_score, risk_level, reasons):
    """
    Local mode returns a mock explanation.
    AWS mode calls Amazon Bedrock.
    """

    if not USE_BEDROCK:
        return (
            f"This claim was classified as {risk_level} risk with a score of "
            f"{round(risk_score, 2)}. Main risk indicators: {', '.join(reasons) if reasons else 'None'}. "
            f"The claim should be routed based on the configured risk threshold."
        )

    client = boto3.client("bedrock-runtime", region_name=AWS_REGION)

    prompt = f"""
You are an AI fraud investigation assistant for a healthcare insurance company.

Analyze this claim and explain why it may or may not require human investigation.

Claim:
- Claim ID: {claim.claim_id}
- Member ID: {claim.member_id}
- Provider ID: {claim.provider_id}
- Diagnosis Code: {claim.diagnosis_code}
- Procedure Code: {claim.procedure_code}
- Billed Amount: {claim.billed_amount}
- Place of Service: {claim.place_of_service}

Risk Score: {risk_score}
Risk Level: {risk_level}
Risk Reasons: {reasons}

Write a clear business explanation for a human Special Investigation Unit reviewer.
Do not make the final decision. Only provide reasoning.
"""

    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 500,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }

    response = client.invoke_model(
        modelId=BEDROCK_MODEL_ID,
        body=json.dumps(body)
    )

    response_body = json.loads(response["body"].read())
    return response_body["content"][0]["text"]