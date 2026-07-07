from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, unique=True, index=True)

    member_id = Column(String, index=True)
    provider_id = Column(String, index=True)

    diagnosis_code = Column(String)
    procedure_code = Column(String)

    billed_amount = Column(Float)
    place_of_service = Column(String)

    normalized = Column(Boolean, default=False)
    enriched = Column(Boolean, default=False)

    risk_score = Column(Float, default=0.0)
    risk_level = Column(String, default="UNKNOWN")

    ai_explanation = Column(Text, nullable=True)

    status = Column(String, default="RECEIVED")
    human_review_required = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    step_function_execution_arn = Column(String, nullable=True)
    governance_status = Column(String, nullable=True)
    final_status = Column(String, nullable=True)


class ProviderProfile(Base):
    __tablename__ = "provider_profiles"

    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(String, unique=True, index=True)

    provider_name = Column(String)
    specialty = Column(String)
    network_status = Column(String)

    historical_claim_count = Column(Integer, default=0)
    historical_denial_rate = Column(Float, default=0.0)
    suspicious_activity_count = Column(Integer, default=0)

    average_billed_amount = Column(Float, default=0.0)
    fraud_watchlist = Column(Boolean, default=False)


class MemberProfile(Base):
    __tablename__ = "member_profiles"

    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(String, unique=True, index=True)

    member_name = Column(String)
    plan_type = Column(String)
    active_coverage = Column(Boolean, default=True)

    claim_count_last_90_days = Column(Integer, default=0)
    high_cost_claim_count = Column(Integer, default=0)


class HumanReviewCase(Base):
    __tablename__ = "human_review_cases"

    id = Column(Integer, primary_key=True, index=True)

    claim_id = Column(String, index=True)
    risk_score = Column(Float)
    risk_level = Column(String)

    ai_explanation = Column(Text)
    reviewer_decision = Column(String, nullable=True)
    reviewer_notes = Column(Text, nullable=True)

    status = Column(String, default="PENDING_REVIEW")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ClaimRiskFeature(Base):
    __tablename__ = "claim_risk_features"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, index=True)

    feature_name = Column(String)
    feature_value = Column(String)
    risk_weight = Column(Float)
    reason = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ClaimFeatureVector(Base):
    __tablename__ = "claim_feature_vectors"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, unique=True, index=True)

    claim_amount = Column(Float, default=0.0)
    provider_denial_rate = Column(Float, default=0.0)
    provider_suspicious_count = Column(Integer, default=0)
    provider_out_of_network = Column(Integer, default=0)
    provider_fraud_watchlist = Column(Integer, default=0)

    member_claim_count_90d = Column(Integer, default=0)
    member_high_cost_claims = Column(Integer, default=0)
    member_active_coverage = Column(Integer, default=1)

    unusual_place_of_service = Column(Integer, default=0)
    amount_vs_provider_average = Column(Float, default=0.0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ModelPrediction(Base):
    __tablename__ = "model_predictions"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, unique=True, index=True)

    fraud_probability = Column(Float)
    model_confidence = Column(Float)
    prediction_label = Column(String)

    model_name = Column(String, default="simulated-healthcare-fraud-risk-model")
    model_version = Column(String, default="v1.0")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ModelEvaluation(Base):
    __tablename__ = "model_evaluations"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, unique=True, index=True)

    evaluation_status = Column(String)
    review_required = Column(Boolean, default=False)
    review_reasons = Column(Text)

    confidence_check = Column(String)
    fraud_probability_check = Column(String)
    feature_volume_check = Column(String)
    explanation_quality_check = Column(String)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

class PipelineAuditLog(Base):
    __tablename__ = "pipeline_audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, index=True)

    pipeline_stage = Column(String)
    status = Column(String)
    details = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())