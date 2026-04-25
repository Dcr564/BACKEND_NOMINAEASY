from app.license.license_factory import LicenseFactory
from app.projector.models import SubscriptionState, SubscriptionStatus


def test_license_creation():
    state = SubscriptionState(
        subscription_id="sub_1",
        plan_id="pro",
        status=SubscriptionStatus.ACTIVE
    )

    license = LicenseFactory.create(state)

    assert license["subscription_id"] == "sub_1"
    assert license["plan_id"] == "pro"
    assert license["status"] == "active"

    assert "valid_until" in license
    assert "max_employees" in license
    assert "signature" in license

    assert license["max_employees"] == 50
