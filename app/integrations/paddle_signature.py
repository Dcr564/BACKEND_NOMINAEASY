import hmac
import hashlib
import time


MAX_AGE = 300


def parse_signature(header: str) -> dict:
    parts = header.split(";")
    sig = {}

    for part in parts:
        if "=" not in part:
            continue
        k, v = part.split("=", 1)
        sig[k] = v

    return sig


def validate_paddle_signature(secret: str, body: bytes, signature_header: str) -> bool:
    try:
        print("SIGNATURE HEADER:", signature_header)

        sig = parse_signature(signature_header)
        ts = sig.get("ts")
        received_hmac = sig.get("h1")

        if not ts or not received_hmac:
            return False

        # ⏱️ Anti replay
        if abs(time.time() - int(ts)) > MAX_AGE:
            return False

        # 🔐 Variante correcta (SIN decode)
        payload_v1 = ts.encode() + b":" + body

        expected_v1 = hmac.new(
            key=secret.encode(),
            msg=payload_v1,
            digestmod=hashlib.sha256
        ).hexdigest()

        # 🔐 Variante fallback
        expected_v2 = hmac.new(
            key=secret.encode(),
            msg=body,
            digestmod=hashlib.sha256
        ).hexdigest()

        return (
            hmac.compare_digest(expected_v1, received_hmac)
            or hmac.compare_digest(expected_v2, received_hmac)
        )

    except Exception as e:
        print("Signature validation error:", str(e))
        return False