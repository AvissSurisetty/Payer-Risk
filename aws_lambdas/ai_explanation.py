def lambda_handler(event, context):
    claim = event["claim"]
    prediction = event["model_prediction"]
    evaluation = event["model_evaluation"]

    explanation = (
        f"Claim {claim['claim_id']} was classified as {event['risk_level']} risk "
        f"with fraud probability {prediction['fraud_probability']} and model confidence "
        f"{prediction['model_confidence']}. Governance status: "
        f"{evaluation['evaluation_status']}. Review reasons: "
        f"{', '.join(evaluation['review_reasons']) if evaluation['review_reasons'] else 'None'}."
    )

    event["ai_explanation"] = explanation
    event["status"] = "AI_EXPLAINED"

    return event    