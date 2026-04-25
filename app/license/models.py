from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class License:
    subscription_id: str
    plan_id: Optional[str]
    status: str
    valid_until: datetime
    signature: str

    def __post_init__(self):
        if not self.subscription_id:
            raise ValueError("subscription_id cannot be empty")

        if not self.status:
            raise ValueError("status cannot be empty")

        if not self.signature:
            raise ValueError("signature cannot be empty")

        if self.valid_until.tzinfo is None:
            raise ValueError("valid_until must be timezone-aware")