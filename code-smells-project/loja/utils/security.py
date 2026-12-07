"""Hash de senhas e tokens assinados (Werkzeug e itsdangerous, instalados com o Flask)."""
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

_HASH_PREFIXES = ("scrypt:", "pbkdf2:")
_TOKEN_SALT = "loja-auth"


def hash_password(plain):
    return generate_password_hash(plain)


def verify_password(plain, stored):
    if not stored or not is_password_hash(stored):
        return False
    return check_password_hash(stored, plain)


def is_password_hash(value):
    return isinstance(value, str) and value.startswith(_HASH_PREFIXES)


def issue_token(secret_key, payload):
    return URLSafeTimedSerializer(secret_key, salt=_TOKEN_SALT).dumps(payload)


def read_token(secret_key, token, max_age):
    """Devolve o payload do token ou None se for inválido/expirado."""
    try:
        return URLSafeTimedSerializer(secret_key, salt=_TOKEN_SALT).loads(token, max_age=max_age)
    except (BadSignature, SignatureExpired):
        return None
