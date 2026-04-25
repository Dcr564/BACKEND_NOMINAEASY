from fastapi import APIRouter, Request, HTTPException
import logging

from app.integrations.paddle_signature import validate_paddle_signature
from app.config import settings
from app.webhooks.paddle_mapper import map_paddle_to_event
from app.event_store.store import EventStore
from app.projector.subscription_projector import SubscriptionProjector

router = APIRouter()
logger = logging.getLogger(__name__)


SUPPORTED_EVENTS = {
    "subscription.created",
    "subscription.updated",
    "subscription.canceled",
    "subscription.activated",
}


@router.post("/webhook/paddle")
async def paddle_webhook(request: Request):

    # 🔐 Leer RAW body (CRÍTICO)
    body = await request.body()

    # 🔍 DEBUG — ver exactamente qué llega
    print("------ WEBHOOK DEBUG ------")
    print("HEADERS:", dict(request.headers))
    print("RAW BODY (bytes):", body)
    try:
        print("RAW BODY (utf-8):", body.decode("utf-8"))
    except Exception as e:
        print("DECODE ERROR:", str(e))

    # 🔐 Obtener header directamente
    signature = request.headers.get("paddle-signature")
    print("SIGNATURE HEADER:", signature)
    print("SECRET USADO:", settings.paddle_secret)

    # 🔐 Validación
    is_valid = validate_paddle_signature(
        settings.paddle_secret,
        body,
        signature
    )

    print("SIGNATURE VALID:", is_valid)

    if not signature or not is_valid:
        print("❌ FIRMA INVALIDA")
        raise HTTPException(status_code=401, detail="Invalid signature")

    print("✅ FIRMA VALIDA")

    # 📦 Parsear JSON SOLO después de validar
    payload = await request.json()

    print("EVENT TYPE:", payload.get("event_type"))

    event_type = payload.get("event_type")

    # 🧹 Filtrar eventos no soportados
    if event_type not in SUPPORTED_EVENTS:
        logger.info(f"Ignored event type: {event_type}")
        return {"status": "ignored"}

    # 🔁 Mapping a evento interno
    event = map_paddle_to_event(payload)

    print("EVENT MAPPED:", event)

    # 💾 Guardar evento (idempotencia)
    if EventStore.exists(event.event_id):
        logger.warning(f"Duplicate event ignored: {event.event_id}")
        return {"status": "duplicate"}

    EventStore.append(event)
    logger.info(f"Event stored: {event.event_id}")

    # 🧠 Proyección SOLO de esta suscripción
    events = EventStore.get_by_subscription(event.subscription_id)
    state = SubscriptionProjector.project(events)

    print("PROJECTED STATE:", state)

    logger.info(f"Projected state: {state}")

    # ⚠️ Paddle solo necesita 200 OK
    return {"status": "verified"}