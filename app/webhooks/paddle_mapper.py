from datetime import datetime, UTC
from app.event_store.models import SubscriptionEvent
from app.integrations.paddle_mapping import try_map_price_to_plan


def map_paddle_to_event(payload: dict) -> SubscriptionEvent:
    # 🔑 tipo de evento
    event_type = payload.get("event_type")

    # 🔑 id único del evento
    event_id = payload.get("event_id")
    if not event_id:
        raise ValueError("Missing event_id in Paddle payload")

    data = payload.get("data", {})

    # 🔑 subscription id
    subscription_id = data.get("id")
    if not subscription_id:
        raise ValueError("Missing subscription id in payload")

    # 🔑 items (pueden venir vacíos)
    items = data.get("items") or []

    price_id = None

    # 🔍 buscar el primer price que mapee a un plan válido
    for item in items:
        price = item.get("price") or {}
        candidate_price_id = price.get("id")

        plan_id = try_map_price_to_plan(candidate_price_id)
        if plan_id:
            price_id = candidate_price_id
            break

    # 🔑 mapping final (puede ser None)
    plan_id = try_map_price_to_plan(price_id)

    return SubscriptionEvent(
        event_id=event_id,
        subscription_id=subscription_id,
        type=event_type,
        occurred_at=datetime.now(UTC),
        payload={
            "plan_id": plan_id
        }
    )