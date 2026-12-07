"""Autenticação por token assinado (itsdangerous, já instalado com o Flask)."""
from functools import wraps

from flask import current_app, g, request
from itsdangerous import BadData, URLSafeTimedSerializer

from database import db
from models.user import User
from utils.errors import ForbiddenError, UnauthorizedError

TOKEN_SALT = 'task-manager-auth'
BEARER_PREFIX = 'Bearer '


def _serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt=TOKEN_SALT)


def issue_token(user):
    return _serializer().dumps({'uid': user.id})


def _user_from_request():
    header = request.headers.get('Authorization', '')
    if not header.startswith(BEARER_PREFIX):
        return None
    token = header[len(BEARER_PREFIX):].strip()
    try:
        payload = _serializer().loads(token, max_age=current_app.config['TOKEN_MAX_AGE'])
    except BadData:
        return None
    user = db.session.get(User, payload.get('uid')) if isinstance(payload, dict) else None
    if user is None or not user.active:
        return None
    return user


def current_user():
    return g.get('current_user')


def auth_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user = _user_from_request()
        if user is None:
            raise UnauthorizedError('Token inválido ou ausente')
        g.current_user = user
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    @auth_required
    def wrapper(*args, **kwargs):
        if not current_user().is_admin():
            raise ForbiddenError('Permissão insuficiente')
        return view(*args, **kwargs)
    return wrapper


def optional_auth(view):
    """Identifica o usuário quando há token válido, sem exigir autenticação."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.current_user = _user_from_request()
        return view(*args, **kwargs)
    return wrapper
