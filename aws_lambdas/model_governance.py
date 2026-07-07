def lambda_handler(event, context):
    prediction = event["model_prediction"]
    fv = event["feature_vector"]

    reasons = []

    if prediction["model_confidence"] < 0.75:
        confidence_check = "FAILED"
        reasons.append("Low model confidence")
    else:
        confidence_check = "PASSED"

    if prediction["fraud_probability"] >= 0.80:
        fraud_check = "FAILED"
        reasons.append("High fraud probability")
    elif prediction["fraud_probability"] >= 0.45:
        fraud_check = "WARNING"
        reasons.append("Medium fraud probability")
    else:
        fraud_check = "PASSED"

    active_features = sum(
        1 for value in fv.values()
        if isinstance(value, (int, float)) and value not in [0, 0.0, 1.0]
    )

    if active_features >= 6:
        feature_check = "FAILED"
        reasons.append("High number of active risk features")
    elif active_features >= 3:
        feature_check = "WARNING"
        reasons.append("Moderate number of active risk features")
    else:
        feature_check = "PASSED"

    if "FAILED" in [confidence_check, fraud_check, feature_check]:
        status = "FAILED_GOVERNANCE"
        review_required = True
    elif "WARNING" in [confidence_check, fraud_check, feature_check]:
        status = "GOVERNANCE_WARNING"
        review_required = True
    else:
        status = "PASSED_GOVERNANCE"
        review_required = False

    event["model_evaluation"] = {
        "evaluation_status": status,
        "review_required": review_required,
        "review_reasons": reasons,
        "confidence_check": confidence_check,
        "fraud_probability_check": fraud_check,
        "feature_volume_check": feature_check
    }

    event["status"] = status

    return event