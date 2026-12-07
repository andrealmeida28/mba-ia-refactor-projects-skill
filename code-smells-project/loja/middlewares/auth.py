"""Autenticação por token Bearer assinado e autorização por tipo de usuário."""
from functools import wraps

from flask import g, request

from ..container import current_services
from ..errors import ForbiddenError, UnauthorizedError
from ..models.constants import TIPO_ADMIN


def _bearer_token():
    header = request.headers.get("Authorization", "")
    return header.removeprefix("Bearer ").strip() if header.startswith("Bearer ") else ""


def require_auth(tipo=None):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            payload = current_services().auth.identificar(_bearer_token())
            if payload is None:
                raise UnauthorizedError("Token inválido ou ausente")
            if tipo and payload.get("tipo") != tipo:
                raise ForbiddenError("Permissão insuficiente")
            g.auth = payload
            return view(*args, **kwargs)
        return wrapper
    return decorator


require_admin = require_auth(TIPO_ADMIN)
