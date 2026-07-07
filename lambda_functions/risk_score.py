def lambda_handler(event, context):
    claim = event["claim"]
    provider = event.get("provider", {})
    member = event.get("member", {})

    score = 0.0
    reasons = []

    if claim["billed_amount"] > 10000:
        score += 0.25
        reasons.append("High billed amount")

    if provider.get("historical_denial_rate", 0) > 0.30:
        score += 0.25
        reasons.append("Provider has high denial rate")

    if provider.get("suspicious_activity_count", 0) > 3:
        score += 0.20
        reasons.append("Provider has suspicious history")

    if member.get("claim_count_last_90_days", 0) > 8:
        score += 0.15
        reasons.append("Member has high recent claim frequency")

    if member.get("high_cost_claim_count", 0) > 2:
        score += 0.15
        reasons.append("Member has multiple high-cost claims")

    if claim["place_of_service"] not in ["hospital", "clinic", "outpatient"]:
        score += 0.10
        reasons.append("Unusual place of service")

    score = min(score, 1.0)

    if score >= 0.75:
        level = "HIGH"
    elif score >= 0.40:
        level = "MEDIUM"
    else:
        level = "LOW"

    return {
        "claim": claim,
        "provider": provider,
        "member": member,
        "risk_score": score,
        "risk_level": level,
        "risk_reasons": reasons
    }