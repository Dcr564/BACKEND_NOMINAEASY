from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Plan:
    id: str
    max_employees: int


PLANS = {
    "basic": Plan(id="basic", max_employees=10),
    "pro": Plan(id="pro", max_employees=50),
}


def resolve_plan_limits(plan_id: str) -> int:
    """
    Versión estricta (para tests o lógica controlada)
    """
    plan = PLANS.get(plan_id)

    if not plan:
        raise ValueError(f"Unknown plan_id: {plan_id}")

    return plan.max_employees


def try_resolve_plan_limits(plan_id: Optional[str]) -> int:
    """
    Versión segura (para producción)
    Nunca rompe el flujo
    """
    if not plan_id:
        return 0

    plan = PLANS.get(plan_id)

    if not plan:
        return 0

    return plan.max_employees