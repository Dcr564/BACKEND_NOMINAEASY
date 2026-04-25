from typing import Optional
from app.config import settings


SANDBOX_PRICE_TO_PLAN = {
    "pri_01kptv0d3h70vsgwv26d8t92n6": "basic",
    "pri_01kptv4acsf6p7sw5hy2s15822": "pro",
}

PROD_PRICE_TO_PLAN = {
    "pri_basic_prod": "basic",
    "pri_pro_prod": "pro",
}


def _get_mapping():
    return (
        PROD_PRICE_TO_PLAN
        if settings.env.lower() == "production"
        else SANDBOX_PRICE_TO_PLAN
    )


def map_price_to_plan(price_id: str) -> str:
    """
    Versión estricta (tests / controlado)
    """
    mapping = _get_mapping()

    plan = mapping.get(price_id)

    if not plan:
        raise ValueError(f"Unknown price_id: {price_id}")

    return plan


def try_map_price_to_plan(price_id: Optional[str]) -> Optional[str]:
    """
    Versión segura (runtime)
    Nunca rompe el flujo
    """
    if not price_id:
        return None

    mapping = _get_mapping()

    return mapping.get(price_id)