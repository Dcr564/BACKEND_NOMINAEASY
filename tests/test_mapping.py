from app.webhooks.paddle_mapper import map_paddle_to_event


def test_mapping_created():
    payload = {
        "event_id": "evt_1",
        "event_type": "subscription.created",
        "data": {
            "id": "sub_1",
            "items": [{
                "price": {
                    "id": "pri_01kptv0d3h70vsgwv26d8t92n6"  # 👈 debe existir en mapping
                }
            }]
        }
    }

    event = map_paddle_to_event(payload)

    assert event.event_id == "evt_1"
    assert event.subscription_id == "sub_1"
    assert event.type == "subscription.created"

    assert event.payload["plan_id"] == "basic"
    
def test_mapping_unknown_price():
    payload = {
        "event_id": "evt_2",
        "event_type": "subscription.created",
        "data": {
            "id": "sub_1",
            "items": [{
                "price": {"id": "unknown_price"}
            }]
        }
    }

    event = map_paddle_to_event(payload)

    assert event.payload["plan_id"] is None