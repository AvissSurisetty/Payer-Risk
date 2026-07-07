import math


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


def lambda_handler(event, context):
    fv = event["feature_vector"]

    raw_score = 0.0
    raw_score += fv["claim_amount"] / 20000 * 1.2
    raw_score += fv["provider_denial_rate"] * 2.0
    raw_score += fv["provider_suspicious_count"] * 0.20
    raw_score += fv["provider_out_of_network"] * 0.70
    raw_score += fv["provider_fraud_watchlist"] * 1.20
    raw_score += fv["member_claim_count_90d"] * 0.07
    raw_score += fv["member_high_cost_claims"] * 0.15
    raw_score += fv["unusual_place_of_service"] * 0.50
    raw_score += fv["amount_vs_provider_average"] * 0.20

    if fv["member_active_coverage"] == 0:
        raw_score += 1.0

    fraud_probability = round(sigmoid(raw_score - 2.5), 4)
    confidence = round(min(0.99, 0.60 + abs(fraud_probability - 0.50)), 4)

    if fraud_probability >= 0.80:
        label = "HIGH_RISK"
        risk_level = "HIGH"
    elif fraud_probability >= 0.45:
        label = "MEDIUM_RISK"
        risk_level = "MEDIUM"
    else:
        label = "LOW_RISK"
        risk_level = "LOW"

    event["model_prediction"] = {
        "fraud_probability": fraud_probability,
        "model_confidence": confidence,
        "prediction_label": label
    }

    event["risk_level"] = risk_level
    event["risk_score"] = fraud_probability
    event["status"] = "MODEL_INFERENCE_COMPLETED"

    return event