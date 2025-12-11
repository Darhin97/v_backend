import base64
import hashlib
import hmac


def get_secret_hash(username: str, client_id: str, client_secret: str):
    """
    cognito requires you to use hmac[sha256] to create a secret hash using username and client_id
    """
    message = username + client_id

    digest = hmac.new(
        client_secret.encode("utf-8"), message.encode("utf-8"), digestmod=hashlib.sha256
    ).digest()
    return base64.b64encode(digest).decode("utf-8")
