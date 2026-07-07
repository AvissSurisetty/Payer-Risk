def lambda_handler(event, context):
    claim = event["claim"]

    providers = {
        "PRV100": {
            "network_status": "IN_NETWORK",
            "historical_denial_rate": 0.12,
            "suspicious_activity_count": 1,
            "average_billed_amount": 1500,
            "fraud_watchlist": False
        },
        "PRV999": {
            "network_status": "OUT_OF_NETWORK",
            "historical_denial_rate": 0.42,
            "suspicious_activity_count": 7,
            "average_billed_amount": 6000,
            "fraud_watchlist": True
        }
    }

    members = {
        "MEM100": {
            "active_coverage": True,
            "claim_count_last_90_days": 2,
            "high_cost_claim_count": 0
        },
        "MEM999": {
            "active_coverage": True,
            "claim_count_last_90_days": 12,
            "high_cost_claim_count": 4
        }
    }

    event["provider"] = providers.get(claim["provider_id"])
    event["member"] = members.get(claim["member_id"])
    event["status"] = "ENRICHED"

    return event