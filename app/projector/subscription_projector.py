from app.event_store.models import SubscriptionEvent
from app.projector.models import SubscriptionState, SubscriptionStatus


class SubscriptionProjector:

    @staticmethod
    def project(events: list[SubscriptionEvent]) -> SubscriptionState:
        if not events:
            return SubscriptionState(
                subscription_id="unknown",
                plan_id=None,
                status=SubscriptionStatus.UNKNOWN
            )

        state = SubscriptionState(
            subscription_id=events[0].subscription_id,
            plan_id=None,
            status=SubscriptionStatus.UNKNOWN
        )

        for event in events:
            event_type = event.type

            # 🟢 Creación / activación
            if event_type in ("subscription.created", "subscription.activated"):
                state = SubscriptionState(
                    subscription_id=state.subscription_id,
                    plan_id=event.payload.get("plan_id") or state.plan_id,
                    status=SubscriptionStatus.ACTIVE
                )

            # 🔄 Cambio de plan
            elif event_type == "subscription.updated":
                state = SubscriptionState(
                    subscription_id=state.subscription_id,
                    plan_id=event.payload.get("plan_id") or state.plan_id,
                    status=state.status
                )

            # 🔴 Cancelación
            elif event_type == "subscription.canceled":
                state = SubscriptionState(
                    subscription_id=state.subscription_id,
                    plan_id=state.plan_id,
                    status=SubscriptionStatus.CANCELED
                )

        return state