from app.models import ClaimFeatureVector


VALID_PLACES_OF_SERVICE = ["hospital", "clinic", "outpatient"]


def build_feature_vector(claim, provider, member):
    provider_denial_rate = provider.historical_denial_rate if provider else 0.0
    provider_suspicious_count = provider.suspicious_activity_count if provider else 0

    provider_out_of_network = 1 if provider and provider.network_status == "OUT_OF_NETWORK" else 0
    provider_fraud_watchlist = 1 if provider and provider.fraud_watchlist else 0

    member_claim_count_90d = member.claim_count_last_90_days if member else 0
    member_high_cost_claims = member.high_cost_claim_count if member else 0
    member_active_coverage = 1 if member and member.active_coverage else 0

    unusual_place_of_service = (
        1 if claim.place_of_service.lower() not in VALID_PLACES_OF_SERVICE else 0
    )

    if provider and provider.average_billed_amount > 0:
        amount_vs_provider_average = claim.billed_amount / provider.average_billed_amount
    else:
        amount_vs_provider_average = 0.0

    return {
        "claim_amount": claim.billed_amount,
        "provider_denial_rate": provider_denial_rate,
        "provider_suspicious_count": provider_suspicious_count,
        "provider_out_of_network": provider_out_of_network,
        "provider_fraud_watchlist": provider_fraud_watchlist,
        "member_claim_count_90d": member_claim_count_90d,
        "member_high_cost_claims": member_high_cost_claims,
        "member_active_coverage": member_active_coverage,
        "unusual_place_of_service": unusual_place_of_service,
        "amount_vs_provider_average": round(amount_vs_provider_average, 2)
    }


def save_feature_vector(db, claim_id, vector):
    existing = db.query(ClaimFeatureVector).filter(
        ClaimFeatureVector.claim_id == claim_id
    ).first()

    if existing:
        for key, value in vector.items():
            setattr(existing, key, value)
    else:
        existing = ClaimFeatureVector(
            claim_id=claim_id,
            **vector
        )
        db.add(existing)

    db.commit()
    db.refresh(existing)

    return existing