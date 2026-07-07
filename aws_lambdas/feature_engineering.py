def lambda_handler(event, context):
    claim = event["claim"]
    provider = event.get("provider")
    member = event.get("member")

    valid_places = ["hospital", "clinic", "outpatient"]

    vector = {
        "claim_amount": claim["billed_amount"],
        "provider_denial_rate": provider["historical_denial_rate"] if provider else 0.0,
        "provider_suspicious_count": provider["suspicious_activity_count"] if provider else 0,
        "provider_out_of_network": 1 if provider and provider["network_status"] == "OUT_OF_NETWORK" else 0,
        "provider_fraud_watchlist": 1 if provider and provider["fraud_watchlist"] else 0,
        "member_claim_count_90d": member["claim_count_last_90_days"] if member else 0,
        "member_high_cost_claims": member["high_cost_claim_count"] if member else 0,
        "member_active_coverage": 1 if member and member["active_coverage"] else 0,
        "unusual_place_of_service": 1 if claim["place_of_service"] not in valid_places else 0,
        "amount_vs_provider_average": round(
            claim["billed_amount"] / provider["average_billed_amount"], 2
        ) if provider and provider["average_billed_amount"] > 0 else 0
    }

    event["feature_vector"] = vector
    event["status"] = "FEATURE_VECTOR_CREATED"

    return event