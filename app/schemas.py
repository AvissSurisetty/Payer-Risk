from pydantic import BaseModel
from typing import Optional


class ClaimCreate(BaseModel):
    claim_id: str
    member_id: str
    provider_id: str
    diagnosis_code: str
    procedure_code: str
    billed_amount: float
    place_of_service: str


class ClaimResponse(BaseModel):
    claim_id: str
    status: str
    risk_score: float
    risk_level: str
    human_review_required: bool
    ai_explanation: Optional[str] = None

    class Config:
        from_attributes = True


class ReviewDecision(BaseModel):
    decision: str
    notes: str