from dataclasses import dataclass
from typing import Optional
from enum import Enum


class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    CANCELED = "canceled"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class SubscriptionState:
    subscription_id: str
    plan_id: Optional[str]
    status: SubscriptionStatus

    def __post_init__(self):
        if not self.subscription_id:
            raise ValueError("subscription_id cannot be empty")