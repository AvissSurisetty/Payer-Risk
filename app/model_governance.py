import json
from app.models import ModelEvaluation


def evaluate_model_prediction(prediction, features, explanation):
    review_reasons = []

    fraud_probability = prediction["fraud_probability"]
    model_confidence = prediction["model_confidence"]

    if model_confidence < 0.75:
        confidence_check = "FAILED"
        review_reasons.append("Low model confidence")
    else:
        confidence_check = "PASSED"

    if fraud_probability >= 0.80:
        fraud_probability_check = "FAILED"
        review_reasons.append("High fraud probability")
    elif fraud_probability >= 0.45:
        fraud_probability_check = "WARNING"
        review_reasons.append("Medium fraud probability")
    else:
        fraud_probability_check = "PASSED"

    if len(features) >= 6:
        feature_volume_check = "FAILED"
        review_reasons.append("High number of risk features")
    elif len(features) >= 3:
        feature_volume_check = "WARNING"
        review_reasons.append("Moderate number of risk features")
    else:
        feature_volume_check = "PASSED"

    if not explanation or len(explanation.strip()) < 80:
        explanation_quality_check = "FAILED"
        review_reasons.append("AI explanation is too short or missing")
    else:
        explanation_quality_check = "PASSED"

    if "FAILED" in [
        confidence_check,
        fraud_probability_check,
        feature_volume_check,
        explanation_quality_check
    ]:
        evaluation_status = "FAILED_GOVERNANCE"
        review_required = True
    elif "WARNING" in [
        confidence_check,
        fraud_probability_check,
        feature_volume_check,
        explanation_quality_check
    ]:
        evaluation_status = "GOVERNANCE_WARNING"
        review_required = True
    else:
        evaluation_status = "PASSED_GOVERNANCE"
        review_required = False

    return {
        "evaluation_status": evaluation_status,
        "review_required": review_required,
        "review_reasons": review_reasons,
        "confidence_check": confidence_check,
        "fraud_probability_check": fraud_probability_check,
        "feature_volume_check": feature_volume_check,
        "explanation_quality_check": explanation_quality_check
    }


def save_model_evaluation(db, claim_id, evaluation):
    existing = db.query(ModelEvaluation).filter(
        ModelEvaluation.claim_id == claim_id
    ).first()

    review_reasons_json = json.dumps(evaluation["review_reasons"])

    if existing:
        existing.evaluation_status = evaluation["evaluation_status"]
        existing.review_required = evaluation["review_required"]
        existing.review_reasons = review_reasons_json
        existing.confidence_check = evaluation["confidence_check"]
        existing.fraud_probability_check = evaluation["fraud_probability_check"]
        existing.feature_volume_check = evaluation["feature_volume_check"]
        existing.explanation_quality_check = evaluation["explanation_quality_check"]
    else:
        existing = ModelEvaluation(
            claim_id=claim_id,
            evaluation_status=evaluation["evaluation_status"],
            review_required=evaluation["review_required"],
            review_reasons=review_reasons_json,
            confidence_check=evaluation["confidence_check"],
            fraud_probability_check=evaluation["fraud_probability_check"],
            feature_volume_check=evaluation["feature_volume_check"],
            explanation_quality_check=evaluation["explanation_quality_check"]
        )
        db.add(existing)

    db.commit()
    db.refresh(existing)

    return existing