import base64
import hashlib
import hmac
import json
import time
from django.conf import settings

def base64url_encode(data: dict) -> str:
    json_bytes = json.dumps(data).encode('utf-8')
    return base64.urlsafe_b64encode(json_bytes).rstrip(b'=').decode('utf-8')

def base64url_decode(b_64str: str) -> dict:
    rem = len(b_64str) % 4
    if rem > 0:
        b_64str += '=' * (4 - rem)
    json_bytes = base64.urlsafe_b64decode(b_64str.encode('utf-8'))
    return json.loads(json_bytes.decode('utf-8'))

def generate_jwt(user_id: int) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "user_id": user_id,
        "iat": int(time.time()),
        "exp": int(time.time()) + (3600 * 2)
    }

    header_b64 = base64url_encode(header)
    payload_b64 = base64url_encode(payload)

    signature_base = f"{header_b64}.{payload_b64}".encode('utf-8')
    signature = hmac.new(
        settings.SECRET_KEY.encode('utf-8'),
        signature_base,
        hashlib.sha256
    ).digest()

    signature_b64 = base64.urlsafe_b64encode(signature).rstrip(b'=').decode('utf-8')

    return f"{header_b64}.{payload_b64}.{signature_b64}"

def decode_jwt(token: str) -> dict | None:
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None

        header_b64, payload_b64, signature_b64 = parts
        signature_base = f"{header_b64}.{payload_b64}".encode('utf-8')

        expected_signature = hmac.new(
            settings.SECRET_KEY.encode('utf-8'),
            signature_base,
            hashlib.sha256
        ).digest()
        expected_signature_b64 = base64.urlsafe_b64encode(expected_signature).rstrip(b'=').decode('utf-8')

        if not hmac.compare_digest(signature_b64.encode('utf-8'), expected_signature_b64.encode('utf-8')):
            return None

        payload = base64url_decode(payload_b64)

        if int(time.time()) > payload.get('exp', 0):
            return None

        return payload
    except Exception:
        return None
