def lambda_handler(event, context):
    claim = event["claim"]
    risk_score = event["risk_score"]
    risk_level = event["risk_level"]
    reasons = event["risk_reasons"]

    explanation = (
        f"Claim {claim['claim_id']} was classified as {risk_level} risk "
        f"with a risk score of {risk_score}. "
        f"Main risk indicators: {', '.join(reasons) if reasons else 'None'}. "
        f"This explanation is intended to support a human investigator, not replace one."
    )

    event["ai_explanation"] = explanation

    return event