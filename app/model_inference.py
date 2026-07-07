import math
from app.models import ModelPrediction


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


def run_fraud_risk_model(feature_vector):
    """
    Simulated ML inference model.

    In production, this would be replaced with:
    - Amazon SageMaker endpoint
    - Bedrock model
    - XGBoost/RandomForest model
    - Real-time fraud detection model
    """

    raw_score = 0.0

    raw_score += feature_vector["claim_amount"] / 20000 * 1.2
    raw_score += feature_vector["provider_denial_rate"] * 2.0
    raw_score += feature_vector["provider_suspicious_count"] * 0.20
    raw_score += feature_vector["provider_out_of_network"] * 0.70
    raw_score += feature_vector["provider_fraud_watchlist"] * 1.20
    raw_score += feature_vector["member_claim_count_90d"] * 0.07
    raw_score += feature_vector["member_high_cost_claims"] * 0.15
    raw_score += feature_vector["unusual_place_of_service"] * 0.50
    raw_score += feature_vector["amount_vs_provider_average"] * 0.20

    if feature_vector["member_active_coverage"] == 0:
        raw_score += 1.0

    fraud_probability = sigmoid(raw_score - 2.5)

    if fraud_probability >= 0.80:
        label = "HIGH_RISK"
    elif fraud_probability >= 0.45:
        label = "MEDIUM_RISK"
    else:
        label = "LOW_RISK"

    model_confidence = min(0.99, 0.60 + abs(fraud_probability - 0.50))

    return {
        "fraud_probability": round(fraud_probability, 4),
        "model_confidence": round(model_confidence, 4),
        "prediction_label": label
    }


def save_model_prediction(db, claim_id, prediction):
    existing = db.query(ModelPrediction).filter(
        ModelPrediction.claim_id == claim_id
    ).first()

    if existing:
        existing.fraud_probability = prediction["fraud_probability"]
        existing.model_confidence = prediction["model_confidence"]
        existing.prediction_label = prediction["prediction_label"]
    else:
        existing = ModelPrediction(
            claim_id=claim_id,
            fraud_probability=prediction["fraud_probability"],
            model_confidence=prediction["model_confidence"],
            prediction_label=prediction["prediction_label"]
        )
        db.add(existing)

    db.commit()
    db.refresh(existing)

    return existing