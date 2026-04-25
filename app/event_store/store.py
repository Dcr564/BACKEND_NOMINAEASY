from typing import List, Dict
from app.event_store.models import SubscriptionEvent


class EventStore:
    _events: List[SubscriptionEvent] = []
    _event_ids: set[str] = set()

    @classmethod
    def append(cls, event: SubscriptionEvent):
        # 🔒 Idempotencia garantizada
        if event.event_id in cls._event_ids:
            return False

        cls._events.append(event)
        cls._event_ids.add(event.event_id)

        return True

    @classmethod
    def get_all(cls) -> List[SubscriptionEvent]:
        return list(cls._events)

    @classmethod
    def get_by_subscription(cls, subscription_id: str) -> List[SubscriptionEvent]:
        return [
            e for e in cls._events
            if e.subscription_id == subscription_id
        ]

    @classmethod
    def exists(cls, event_id: str) -> bool:
        return event_id in cls._event_ids