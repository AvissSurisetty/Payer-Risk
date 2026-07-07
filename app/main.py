import os   
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models import ClaimRiskFeature
from app.database import Base, engine, get_db
from app.models import Claim, HumanReviewCase, ClaimRiskFeature, ClaimFeatureVector, ModelPrediction
from app.schemas import ClaimCreate, ClaimResponse, ReviewDecision
from app.pipeline import run_claim_pipeline
from app.models import (
    Claim,
    HumanReviewCase,
    ClaimRiskFeature,
    ClaimFeatureVector,
    ModelPrediction,
    ModelEvaluation,
    PipelineAuditLog
)
from app.aws_pipeline import start_step_function_pipeline

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Payer Risk Intelligence Platform",
    description="Healthcare insurance AI/ML risk pipeline with human-in-the-loop review",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Payer Risk Intelligence Platform is running",
        "docs": "/docs"
    }
@app.get("/claims")
def list_claims(db: Session = Depends(get_db)):
    return db.query(Claim).order_by(Claim.created_at.desc()).all()
@app.get("/claims/{claim_id}", response_model=ClaimResponse)
def get_claim(claim_id: str, db: Session = Depends(get_db)):
    claim = (
        db.query(Claim)
        .filter(Claim.claim_id == claim_id)
        .first()
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )

    return claim
    
@app.post("/claims", response_model=ClaimResponse)
def submit_claim(payload: ClaimCreate, db: Session = Depends(get_db)):
    existing = db.query(Claim).filter(Claim.claim_id == payload.claim_id).first()

    if existing:
        raise HTTPException(status_code=400, detail="Claim ID already exists")

    claim = Claim(
        claim_id=payload.claim_id,
        member_id=payload.member_id,
        provider_id=payload.provider_id,
        diagnosis_code=payload.diagnosis_code,
        procedure_code=payload.procedure_code,
        billed_amount=payload.billed_amount,
        place_of_service=payload.place_of_service,
        status="RECEIVED"
    )

    db.add(claim)
    db.commit()
    db.refresh(claim)

    USE_AWS_PIPELINE = os.getenv("USE_AWS_PIPELINE", "false").lower() == "true"

    if USE_AWS_PIPELINE:
        execution_arn = start_step_function_pipeline(claim)
        claim.step_function_execution_arn = execution_arn
        claim.status = "PIPELINE_STARTED"
        db.commit()
        db.refresh(claim)
        return claim

    processed_claim = run_claim_pipeline(db, claim)
    return processed_claim

@app.get("/claims/{claim_id}", response_model=ClaimResponse)
def get_claim(claim_id: str, db: Session = Depends(get_db)):
    claim = (
        db.query(Claim)
        .filter(Claim.claim_id == claim_id)
        .first()
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )

    return claim

@app.get("/claims/{claim_id}", response_model=ClaimResponse)
def get_claim(claim_id: str, db: Session = Depends(get_db)):
    claim = (
        db.query(Claim)
        .filter(Claim.claim_id == claim_id)
        .first()
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )

    return claim
@app.get("/claims/{claim_id}/features")
def get_claim_features(claim_id: str, db: Session = Depends(get_db)):
    features = db.query(ClaimRiskFeature).filter(
        ClaimRiskFeature.claim_id == claim_id
    ).all()

    return features


@app.get("/reviews")
def get_pending_reviews(db: Session = Depends(get_db)):
    cases = db.query(HumanReviewCase).filter(
        HumanReviewCase.status == "PENDING_REVIEW"
    ).all()

    return cases
@app.get("/claims/{claim_id}/feature-vector")
def get_claim_feature_vector(claim_id: str, db: Session = Depends(get_db)):
    vector = db.query(ClaimFeatureVector).filter(
        ClaimFeatureVector.claim_id == claim_id
    ).first()

    if not vector:
        raise HTTPException(status_code=404, detail="Feature vector not found")

    return vector


@app.get("/claims/{claim_id}/model-prediction")
def get_model_prediction(claim_id: str, db: Session = Depends(get_db)):
    prediction = db.query(ModelPrediction).filter(
        ModelPrediction.claim_id == claim_id
    ).first()

    if not prediction:
        raise HTTPException(status_code=404, detail="Model prediction not found")

    return prediction


@app.get("/claims/{claim_id}/pipeline-audit")
def get_pipeline_audit(claim_id: str, db: Session = Depends(get_db)):
    claim = db.query(Claim).filter(
        Claim.claim_id == claim_id
    ).first()

    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    features = db.query(ClaimRiskFeature).filter(
        ClaimRiskFeature.claim_id == claim_id
    ).all()

    vector = db.query(ClaimFeatureVector).filter(
        ClaimFeatureVector.claim_id == claim_id
    ).first()

    prediction = db.query(ModelPrediction).filter(
        ModelPrediction.claim_id == claim_id
    ).first()

    evaluation = db.query(ModelEvaluation).filter(
        ModelEvaluation.claim_id == claim_id
    ).first()

    audit_logs = db.query(PipelineAuditLog).filter(
        PipelineAuditLog.claim_id == claim_id
    ).all()

    return {
        "claim": claim,
        "risk_features": features,
        "feature_vector": vector,
        "model_prediction": prediction,
        "model_evaluation": evaluation,
        "audit_logs": audit_logs
    }
@app.get("/claims/{claim_id}/model-evaluation")
def get_model_evaluation(claim_id: str, db: Session = Depends(get_db)):
    evaluation = db.query(ModelEvaluation).filter(
        ModelEvaluation.claim_id == claim_id
    ).first()

    if not evaluation:
        raise HTTPException(status_code=404, detail="Model evaluation not found")

    return evaluation
@app.post("/reviews/{review_id}/decision")
def review_decision(
    review_id: int,
    payload: ReviewDecision,
    db: Session = Depends(get_db)
):
    case = db.query(HumanReviewCase).filter(
        HumanReviewCase.id == review_id
    ).first()

    if not case:
        raise HTTPException(status_code=404, detail="Review case not found")

    claim = db.query(Claim).filter(
        Claim.claim_id == case.claim_id
    ).first()

    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    case.reviewer_decision = payload.decision
    case.reviewer_notes = payload.notes
    case.status = "COMPLETED"

    if payload.decision.upper() == "APPROVE":
        claim.status = "HUMAN_APPROVED"
    elif payload.decision.upper() == "DENY":
        claim.status = "HUMAN_DENIED"
    elif payload.decision.upper() == "INVESTIGATE":
        claim.status = "UNDER_INVESTIGATION"
    else:
        claim.status = "REVIEW_COMPLETED"

    db.commit()

    return {
        "message": "Review decision submitted",
        "claim_id": claim.claim_id,
        "claim_status": claim.status,
        "review_decision": case.reviewer_decision
    }

