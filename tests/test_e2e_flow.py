from app.event_store.store import EventStore
from app.projector.subscription_projector import SubscriptionProjector
from app.license.license_factory import LicenseFactory
from app.event_store.models import SubscriptionEvent
from app.projector.models import SubscriptionStatus

from datetime import UTC, datetime


def test_full_flow():
    # 🧹 Reset store
    EventStore._events = []
    EventStore._event_ids = set()

    # 🟢 Crear suscripción
    EventStore.append(SubscriptionEvent(
        "1",
        "sub_1",
        "subscription.created",
        datetime.now(UTC),
        {"plan_id": "basic"}
    ))

    # 🔄 Cambio de plan
    EventStore.append(SubscriptionEvent(
        "2",
        "sub_1",
        "subscription.updated",
        datetime.now(UTC),
        {"plan_id": "pro"}
    ))

    # 🧠 Proyección
    events = EventStore.get_by_subscription("sub_1")
    state = SubscriptionProjector.project(events)

    # 📜 Licencia
    license = LicenseFactory.create(state)

    # ✅ Validaciones
    assert state.plan_id == "pro"
    assert state.status == SubscriptionStatus.ACTIVE

    assert license["plan_id"] == "pro"
    assert "signature" in license