import os
import requests
import pandas as pd
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8080")

st.set_page_config(
    page_title="Payer Risk Intelligence Operations Center",
    layout="wide"
)

st.title("Payer Risk Intelligence Operations Center")
st.caption("Enterprise AI/ML pipeline dashboard for healthcare insurance fraud investigation")


def api_get(path):
    response = requests.get(f"{BACKEND_URL}{path}", timeout=10)
    response.raise_for_status()
    return response.json()


def api_post(path, payload):
    response = requests.post(f"{BACKEND_URL}{path}", json=payload, timeout=10)
    response.raise_for_status()
    return response.json()


def risk_badge(level):
    if level == "HIGH":
        return "🔴 HIGH"
    if level == "MEDIUM":
        return "🟡 MEDIUM"
    if level == "LOW":
        return "🟢 LOW"
    return "⚪ UNKNOWN"


def load_claims():
    return api_get("/claims")


def load_claim(claim_id):
    return api_get(f"/claims/{claim_id}")


def load_audit(claim_id):
    return api_get(f"/claims/{claim_id}/pipeline-audit")


def load_reviews():
    return api_get("/reviews")


claims = load_claims()

if claims:
    df = pd.DataFrame(claims)
else:
    df = pd.DataFrame()

tab1, tab2, tab3 = st.tabs(
    ["Operations Overview", "Claim Investigation", "Human Review Queue"]
)

with tab1:
    st.subheader("Pipeline Operations Summary")

    if df.empty:
        st.info("No claims found.")
    else:
        total_claims = len(df)
        pending_review = len(df[df["human_review_required"] == True])
        high_risk = len(df[df["risk_level"] == "HIGH"])
        auto_cleared = len(df[df["status"] == "AUTO_CLEARED"])

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Claims", total_claims)
        col2.metric("Pending Human Review", pending_review)
        col3.metric("High-Risk Claims", high_risk)
        col4.metric("Auto Cleared", auto_cleared)

        st.markdown("### Risk Distribution")

        risk_counts = df["risk_level"].value_counts().reset_index()
        risk_counts.columns = ["Risk Level", "Count"]
        st.bar_chart(risk_counts.set_index("Risk Level"))

        st.markdown("### Claims Worklist")

        display_df = df[
            [
                "claim_id",
                "member_id",
                "provider_id",
                "billed_amount",
                "risk_score",
                "risk_level",
                "status",
                "human_review_required",
            ]
        ].copy()

        display_df["risk_level"] = display_df["risk_level"].apply(risk_badge)

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

with tab2:
    st.subheader("Claim Investigation Workspace")

    if df.empty:
        st.info("No claims available for investigation.")
    else:
        selected_claim_id = st.selectbox(
            "Select claim for investigation",
            df["claim_id"].tolist()
        )

        claim = load_claim(selected_claim_id)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Risk Score", round(claim.get("risk_score", 0), 4))
        col2.metric("Risk Level", claim.get("risk_level", "UNKNOWN"))
        col3.metric("Claim Status", claim.get("status", "UNKNOWN"))
        col4.metric("Human Review", str(claim.get("human_review_required", False)))

        st.markdown("---")

        left, right = st.columns([1.2, 1])

        with left:
            st.markdown("### AI Investigation Summary")
            st.write(claim.get("ai_explanation") or "No explanation available.")

            st.markdown("### Claim Profile")
            profile_df = pd.DataFrame(
                [
                    {
                        "Field": "Claim ID",
                        "Value": claim.get("claim_id")
                    },
                    {
                        "Field": "Member ID",
                        "Value": claim.get("member_id")
                    },
                    {
                        "Field": "Provider ID",
                        "Value": claim.get("provider_id")
                    },
                    {
                        "Field": "Diagnosis Code",
                        "Value": claim.get("diagnosis_code")
                    },
                    {
                        "Field": "Procedure Code",
                        "Value": claim.get("procedure_code")
                    },
                    {
                        "Field": "Billed Amount",
                        "Value": claim.get("billed_amount")
                    },
                    {
                        "Field": "Place of Service",
                        "Value": claim.get("place_of_service")
                    }
                ]
            )
            st.dataframe(profile_df, use_container_width=True, hide_index=True)

        with right:
            st.markdown("### Pipeline Timeline")

            timeline = [
                "Claim Received",
                "Claim Normalized",
                "Member & Provider Data Enriched",
                "Risk Features Generated",
                "Feature Vector Created",
                "ML Model Inference Completed",
                "Model Governance Evaluated",
                "AI Explanation Generated",
                "Human Review Routing Completed",
            ]

            for step in timeline:
                st.success(f"✓ {step}")

        st.markdown("---")

        if st.button("Load Full AI/ML Pipeline Audit"):
            audit = load_audit(selected_claim_id)

            audit_tab1, audit_tab2, audit_tab3, audit_tab4, audit_tab5 = st.tabs(
                [
                    "Risk Features",
                    "Feature Vector",
                    "Model Prediction",
                    "Model Governance",
                    "Audit Logs",
                ]
            )

            with audit_tab1:
                st.json(audit.get("risk_features"))

            with audit_tab2:
                st.json(audit.get("feature_vector"))

            with audit_tab3:
                st.json(audit.get("model_prediction"))

            with audit_tab4:
                st.json(audit.get("model_evaluation"))

            with audit_tab5:
                st.json(audit.get("audit_logs"))

with tab3:
    st.subheader("Human Review Queue")

    try:
        reviews = load_reviews()
    except Exception as e:
        st.error(f"Failed to load review queue: {e}")
        reviews = []

    if not reviews:
        st.success("No pending human review cases.")
    else:
        review_df = pd.DataFrame(reviews)

        st.dataframe(
            review_df[
                [
                    "id",
                    "claim_id",
                    "risk_score",
                    "risk_level",
                    "status",
                    "created_at",
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        selected_review = st.selectbox(
            "Select review case",
            reviews,
            format_func=lambda r: f"Review #{r['id']} | Claim {r['claim_id']} | {r['risk_level']}"
        )

        st.markdown("### Investigator Case Summary")
        st.json(selected_review)

        decision = st.selectbox(
            "Investigator Decision",
            ["APPROVE", "DENY", "INVESTIGATE", "REQUEST_MORE_INFO"]
        )

        notes = st.text_area(
            "Investigator Notes",
            "Reviewed AI-generated risk explanation, model prediction, and governance results."
        )

        if st.button("Submit Investigator Decision"):
            result = api_post(
                f"/reviews/{selected_review['id']}/decision",
                {
                    "decision": decision,
                    "notes": notes
                }
            )

            st.success("Investigator decision submitted successfully.")
            st.json(result)