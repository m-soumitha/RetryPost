
import re

from app.workers.delivery_worker import generate_signature


def test_signature_is_generated():
    payload = {"event": "order.created"}
    secret = "test-secret"

    signature = generate_signature(payload, secret)

    assert isinstance(signature, str)
    assert len(signature) == 64
    assert re.fullmatch(r"[0-9a-f]{64}", signature)


def test_same_payload_generates_same_signature():
    payload = {"event": "order.created", "order_id": 101}
    secret = "test-secret"

    signature_one = generate_signature(payload, secret)
    signature_two = generate_signature(payload, secret)

    assert signature_one == signature_two


def test_payload_key_order_does_not_change_signature():
    payload_one = {"event": "order.created", "order_id": 101}
    payload_two = {"order_id": 101, "event": "order.created"}

    signature_one = generate_signature(payload_one, "test-secret")
    signature_two = generate_signature(payload_two, "test-secret")

    assert signature_one == signature_two


def test_different_secrets_generate_different_signatures():
    payload = {"event": "order.created"}

    signature_one = generate_signature(payload, "secret-one")
    signature_two = generate_signature(payload, "secret-two")

    assert signature_one != signature_two
