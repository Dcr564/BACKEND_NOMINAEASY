import json
import hmac
import hashlib
from dataclasses import asdict
from datetime import UTC, datetime, timedelta

from app.projector.models import SubscriptionState
from app.config import settings
from app.business.plans import try_resolve_plan_limits
from app.license.models import License


class LicenseFactory:

    @staticmethod
    def create(state: SubscriptionState) -> dict:
        # ⏳ Política de validez
        now = datetime.now(UTC)

        if state.status == "active":
            valid_until_dt = now + timedelta(days=30)
        else:
            valid_until_dt = now

        # ⚠️ string para firma (NO cambiar)
        valid_until_str = valid_until_dt.isoformat()

        # 📊 Límites del plan (seguro)
        max_employees = try_resolve_plan_limits(state.plan_id)

        # 📦 Payload base (SIN firma)
        payload = {
            "subscription_id": state.subscription_id,
            "plan_id": state.plan_id,
            "status": state.status,
            "valid_until": valid_until_str,
            "max_employees": max_employees
        }

        # 🔐 Canonicalización determinista
        canonical = json.dumps(
            payload,
            separators=(",", ":"),
            sort_keys=True
        )

        # 🔏 Firma HMAC
        signature = hmac.new(
            settings.license_secret.encode(),
            canonical.encode(),
            hashlib.sha256
        ).hexdigest()

        # 🧱 Modelo interno fuerte
        license_obj = License(
            subscription_id=state.subscription_id,
            plan_id=state.plan_id,
            status=state.status,
            valid_until=valid_until_dt,  # 👈 datetime real
            signature=signature
        )

        # 📤 Salida serializable (mantiene compatibilidad)
        result = asdict(license_obj)
        result["valid_until"] = valid_until_str  # 👈 forzamos string

        # añadimos campo derivado
        result["max_employees"] = max_employees

        return result