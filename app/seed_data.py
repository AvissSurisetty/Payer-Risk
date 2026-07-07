from app.database import SessionLocal, engine
from app.models import Base, ProviderProfile, MemberProfile


def seed():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    providers = [
        ProviderProfile(
            provider_id="PRV100",
            provider_name="NorthStar Imaging Center",
            specialty="Radiology",
            network_status="IN_NETWORK",
            historical_claim_count=1200,
            historical_denial_rate=0.12,
            suspicious_activity_count=1,
            average_billed_amount=1500,
            fraud_watchlist=False
        ),
        ProviderProfile(
            provider_id="PRV999",
            provider_name="RapidCare Diagnostics",
            specialty="Diagnostic Imaging",
            network_status="OUT_OF_NETWORK",
            historical_claim_count=800,
            historical_denial_rate=0.42,
            suspicious_activity_count=7,
            average_billed_amount=6000,
            fraud_watchlist=True
        )
    ]

    members = [
        MemberProfile(
            member_id="MEM100",
            member_name="John Smith",
            plan_type="Gold PPO",
            active_coverage=True,
            claim_count_last_90_days=2,
            high_cost_claim_count=0
        ),
        MemberProfile(
            member_id="MEM999",
            member_name="Jane Doe",
            plan_type="Silver HMO",
            active_coverage=True,
            claim_count_last_90_days=12,
            high_cost_claim_count=4
        )
    ]

    for provider in providers:
        existing = db.query(ProviderProfile).filter(
            ProviderProfile.provider_id == provider.provider_id
        ).first()

        if existing:
            existing.provider_name = provider.provider_name
            existing.specialty = provider.specialty
            existing.network_status = provider.network_status
            existing.historical_claim_count = provider.historical_claim_count
            existing.historical_denial_rate = provider.historical_denial_rate
            existing.suspicious_activity_count = provider.suspicious_activity_count
            existing.average_billed_amount = provider.average_billed_amount
            existing.fraud_watchlist = provider.fraud_watchlist
        else:
            db.add(provider)

    for member in members:
        existing = db.query(MemberProfile).filter(
            MemberProfile.member_id == member.member_id
        ).first()

        if existing:
            existing.member_name = member.member_name
            existing.plan_type = member.plan_type
            existing.active_coverage = member.active_coverage
            existing.claim_count_last_90_days = member.claim_count_last_90_days
            existing.high_cost_claim_count = member.high_cost_claim_count
        else:
            db.add(member)

    db.commit()
    db.close()

    print("Seed data inserted successfully.")


if __name__ == "__main__":
    seed()