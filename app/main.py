from fastapi import FastAPI, HTTPException, Query
from app.webhooks.paddle import router as paddle_router
from app.config import settings

from app.event_store.store import EventStore
from app.projector.subscription_projector import SubscriptionProjector
from app.license.license_factory import LicenseFactory


app = FastAPI(title="NominaEasy Backend")

# 🔌 Routers
app.include_router(paddle_router)


# 🟢 Health check
@app.get("/")
def root():
    return {"status": "NominaEasy backend running"}


# 🧪 Config test
@app.get("/config-test")
def config_test():
    return {
        "env": settings.env,
        "paddle_secret_loaded": settings.paddle_secret is not None,
        "license_secret_loaded": settings.license_secret is not None
    }


# 📜 Obtener licencia (por suscripción)
@app.get("/license")
def get_license(subscription_id: str = Query(...)):
    events = EventStore.get_by_subscription(subscription_id)

    if not events:
        raise HTTPException(status_code=404, detail="Subscription not found")

    state = SubscriptionProjector.project(events)

    license = LicenseFactory.create(state)

    return license