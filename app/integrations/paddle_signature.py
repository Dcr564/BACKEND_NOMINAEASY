import hmac
import hashlib
import time


MAX_AGE = 300  # 5 minutos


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
            print("❌ Missing ts or h1")
            return False

        # ⏱️ Anti-replay CORRECTO (sin abs)
        current_time = int(time.time())
        timestamp = int(ts)

        if current_time - timestamp > MAX_AGE:
            print("❌ Timestamp too old")
            return False

        # 🔐 Payload EXACTO requerido por Paddle v2
        signed_payload = ts.encode() + b":" + body

        expected_hmac = hmac.new(
            key=secret.encode(),
            msg=signed_payload,
            digestmod=hashlib.sha256
        ).hexdigest()

        is_valid = hmac.compare_digest(expected_hmac, received_hmac)

        print("EXPECTED HMAC:", expected_hmac)
        print("RECEIVED HMAC:", received_hmac)
        print("SIGNATURE VALID:", is_valid)

        return is_valid

    except Exception as e:
        print("Signature validation error:", str(e))
        return False