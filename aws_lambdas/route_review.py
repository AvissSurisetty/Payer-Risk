def lambda_handler(event, context):
    evaluation = event["model_evaluation"]

    if evaluation["review_required"]:
        event["human_review_required"] = True
        event["final_status"] = "PENDING_HUMAN_REVIEW"
    else:
        event["human_review_required"] = False
        event["final_status"] = "AUTO_CLEARED"

    return event