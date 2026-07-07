def lambda_handler(event, context):
    claim = event["claim"]

    claim["normalized"] = True
    claim["status"] = "NORMALIZED"

    claim["diagnosis_code"] = claim["diagnosis_code"].upper().strip()
    claim["procedure_code"] = claim["procedure_code"].upper().strip()
    claim["place_of_service"] = claim["place_of_service"].lower().strip()

    return {
        "claim": claim
    }