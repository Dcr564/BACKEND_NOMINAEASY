from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any


@dataclass(frozen=True)
class SubscriptionEvent:
    event_id: str
    subscription_id: str
    type: str
    occurred_at: datetime
    payload: Dict[str, Any]

    def __post_init__(self):
        # 🔐 Validación básica
        if not self.event_id:
            raise ValueError("event_id cannot be empty")

        if not self.subscription_id:
            raise ValueError("subscription_id cannot be empty")

        if not self.type:
            raise ValueError("event type cannot be empty")

        # 🕒 Validar datetime
        if self.occurred_at.tzinfo is None:
            raise ValueError("occurred_at must be timezone-aware")