from app.models import Claim, ProviderProfile, MemberProfile, HumanReviewCase
from app.risk_engine import calculate_risk_score, save_risk_features
from app.feature_engineering import build_feature_vector, save_feature_vector
from app.model_inference import run_fraud_risk_model, save_model_prediction
from app.model_governance import evaluate_model_prediction, save_model_evaluation
from app.ai_explainer import generate_ai_explanation


def map_prediction_to_claim_risk(prediction):
    fraud_probability = prediction["fraud_probability"]

    if fraud_probability >= 0.80:
        return "HIGH", fraud_probability
    elif fraud_probability >= 0.45:
        return "MEDIUM", fraud_probability
    else:
        return "LOW", fraud_probability


def run_claim_pipeline(db, claim: Claim):
    # Stage 1: Normalize
    claim.normalized = True
    claim.status = "NORMALIZED"
    db.commit()

    # Stage 2: Enrichment
    provider = db.query(ProviderProfile).filter(
        ProviderProfile.provider_id == claim.provider_id
    ).first()

    member = db.query(MemberProfile).filter(
        MemberProfile.member_id == claim.member_id
    ).first()

    claim.enriched = True
    claim.status = "ENRICHED"
    db.commit()

    # Stage 3: Risk feature extraction
    rule_score, rule_level, reasons, features = calculate_risk_score(
        claim=claim,
        provider=provider,
        member=member
    )

    save_risk_features(db, claim.claim_id, features)

    # Stage 4: Feature vector creation
    feature_vector = build_feature_vector(
        claim=claim,
        provider=provider,
        member=member
    )

    save_feature_vector(
        db=db,
        claim_id=claim.claim_id,
        vector=feature_vector
    )

    claim.status = "FEATURE_VECTOR_CREATED"
    db.commit()

    # Stage 5: Model inference
    prediction = run_fraud_risk_model(feature_vector)

    save_model_prediction(
        db=db,
        claim_id=claim.claim_id,
        prediction=prediction
    )

    risk_level, risk_score = map_prediction_to_claim_risk(prediction)

    claim.risk_score = risk_score
    claim.risk_level = risk_level
    claim.status = "MODEL_INFERENCE_COMPLETED"
    db.commit()

    # Stage 6: AI explanation
    model_reasons = reasons + [
        f"ML model predicted fraud probability of {prediction['fraud_probability']}",
        f"Model confidence is {prediction['model_confidence']}",
        f"Prediction label is {prediction['prediction_label']}"
    ]

    explanation = generate_ai_explanation(
        claim=claim,
        risk_score=risk_score,
        risk_level=risk_level,
        reasons=model_reasons
    )

    claim.ai_explanation = explanation
    claim.status = "AI_EXPLAINED"
    db.commit()

    # Stage 7: Model governance / evaluation
    evaluation = evaluate_model_prediction(
        prediction=prediction,
        features=features,
        explanation=explanation
    )

    save_model_evaluation(
        db=db,
        claim_id=claim.claim_id,
        evaluation=evaluation
    )

    claim.status = evaluation["evaluation_status"]
    db.commit()

    # Stage 8: Human review routing
    if evaluation["review_required"]:
        claim.human_review_required = True
        claim.status = "PENDING_HUMAN_REVIEW"

        existing_case = db.query(HumanReviewCase).filter(
            HumanReviewCase.claim_id == claim.claim_id
        ).first()

        if not existing_case:
            db.add(
                HumanReviewCase(
                    claim_id=claim.claim_id,
                    risk_score=risk_score,
                    risk_level=risk_level,
                    ai_explanation=explanation,
                    status="PENDING_REVIEW"
                )
            )
    else:
        claim.human_review_required = False
        claim.status = "AUTO_CLEARED"

    db.commit()
    db.refresh(claim)

    return claim