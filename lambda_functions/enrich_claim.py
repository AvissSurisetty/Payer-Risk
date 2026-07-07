def lambda_handler(event, context):
    claim = event["claim"]

    provider_profiles = {
        "PRV100": {
            "historical_denial_rate": 0.12,
            "suspicious_activity_count": 1,
            "network_status": "IN_NETWORK"
        },
        "PRV999": {
            "historical_denial_rate": 0.42,
            "suspicious_activity_count": 7,
            "network_status": "OUT_OF_NETWORK"
        }
    }

    member_profiles = {
        "MEM100": {
            "claim_count_last_90_days": 2,
            "high_cost_claim_count": 0
        },
        "MEM999": {
            "claim_count_last_90_days": 12,
            "high_cost_claim_count": 4
        }
    }

    provider = provider_profiles.get(claim["provider_id"], {})
    member = member_profiles.get(claim["member_id"], {})

    return {
        "claim": claim,
        "provider": provider,
        "member": member
    }