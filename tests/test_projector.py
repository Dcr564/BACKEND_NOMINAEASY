from app.projector.subscription_projector import SubscriptionProjector
from app.projector.models import SubscriptionStatus
from app.event_store.models import SubscriptionEvent

from datetime import UTC, datetime


def test_projection_flow():
    events = [
        SubscriptionEvent(
            "1",
            "sub_1",
            "subscription.created",
            datetime.now(UTC),
            {"plan_id": "basic"}
        ),
        SubscriptionEvent(
            "2",
            "sub_1",
            "subscription.updated",
            datetime.now(UTC),
            {"plan_id": "pro"}
        ),
        SubscriptionEvent(
            "3",
            "sub_1",
            "subscription.canceled",
            datetime.now(UTC),
            {}
        )
    ]

    state = SubscriptionProjector.project(events)

    assert state.plan_id == "pro"
    assert state.status == SubscriptionStatus.CANCELED