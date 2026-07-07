from app.models import ClaimRiskFeature


def generate_risk_features(claim, provider, member):
    features = []

    def add(name, value, weight, reason):
        features.append({
            "feature_name": name,
            "feature_value": str(value),
            "risk_weight": weight,
            "reason": reason
        })

    if claim.billed_amount >= 15000:
        add(
            "high_billed_amount",
            claim.billed_amount,
            0.20,
            "Claim billed amount is unusually high."
        )
    elif claim.billed_amount >= 10000:
        add(
            "moderate_billed_amount",
            claim.billed_amount,
            0.10,
            "Claim billed amount is moderately high."
        )

    if claim.place_of_service.lower() not in ["hospital", "clinic", "outpatient"]:
        add(
            "unusual_place_of_service",
            claim.place_of_service,
            0.10,
            "Place of service is unusual or not recognized."
        )

    if provider:
        if provider.network_status == "OUT_OF_NETWORK":
            add(
                "out_of_network_provider",
                provider.network_status,
                0.15,
                "Provider is out of network."
            )

        if provider.historical_denial_rate >= 0.40:
            add(
                "high_provider_denial_rate",
                provider.historical_denial_rate,
                0.20,
                "Provider has a high historical denial rate."
            )

        if provider.suspicious_activity_count >= 5:
            add(
                "provider_suspicious_history",
                provider.suspicious_activity_count,
                0.20,
                "Provider has previous suspicious activity."
            )

        if provider.fraud_watchlist:
            add(
                "provider_fraud_watchlist",
                provider.fraud_watchlist,
                0.25,
                "Provider is on internal fraud watchlist."
            )

        if provider.average_billed_amount > 0 and claim.billed_amount > provider.average_billed_amount * 2:
            add(
                "above_provider_average",
                claim.billed_amount,
                0.10,
                "Claim amount is more than twice the provider's historical average."
            )

    else:
        add(
            "missing_provider_profile",
            claim.provider_id,
            0.15,
            "Provider profile was not found."
        )

    if member:
        if not member.active_coverage:
            add(
                "inactive_member_coverage",
                member.active_coverage,
                0.30,
                "Member coverage is inactive."
            )

        if member.claim_count_last_90_days >= 10:
            add(
                "high_member_claim_frequency",
                member.claim_count_last_90_days,
                0.15,
                "Member has high claim frequency in the last 90 days."
            )

        if member.high_cost_claim_count >= 3:
            add(
                "member_high_cost_history",
                member.high_cost_claim_count,
                0.10,
                "Member has multiple recent high-cost claims."
            )

    else:
        add(
            "missing_member_profile",
            claim.member_id,
            0.15,
            "Member profile was not found."
        )

    return features


def calculate_risk_score(claim, provider, member):
    features = generate_risk_features(claim, provider, member)

    score = sum(feature["risk_weight"] for feature in features)
    score = min(score, 1.0)

    if score >= 0.75:
        level = "HIGH"
    elif score >= 0.40:
        level = "MEDIUM"
    else:
        level = "LOW"

    reasons = [feature["reason"] for feature in features]

    return score, level, reasons, features


def save_risk_features(db, claim_id, features):
    existing = db.query(ClaimRiskFeature).filter(
        ClaimRiskFeature.claim_id == claim_id
    ).all()

    for row in existing:
        db.delete(row)

    for feature in features:
        db.add(
            ClaimRiskFeature(
                claim_id=claim_id,
                feature_name=feature["feature_name"],
                feature_value=feature["feature_value"],
                risk_weight=feature["risk_weight"],
                reason=feature["reason"]
            )
        )

    db.commit()