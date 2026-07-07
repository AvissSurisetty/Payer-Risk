def lambda_handler(event, context):
    risk_level = event["risk_level"]

    if risk_level in ["HIGH", "MEDIUM"]:
        event["human_review_required"] = True
        event["final_status"] = "PENDING_HUMAN_REVIEW"
    else:
        event["human_review_required"] = False
        event["final_status"] = "AUTO_CLEARED"

    return event