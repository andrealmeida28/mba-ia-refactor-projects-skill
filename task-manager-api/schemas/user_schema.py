"""Validação de entrada e serialização de saída de usuários."""
from schemas.common import require_payload
from utils.constants import MIN_PASSWORD_LENGTH, ROLE_USER, VALID_ROLES
from utils.errors import ValidationError
from utils.helpers import validate_email


def check_email(email):
    if not validate_email(email):
        raise ValidationError('Email inválido')
    return email


def check_role(role):
    if role not in VALID_ROLES:
        raise ValidationError('Role inválido')
    return role


def check_name(name):
    if not isinstance(name, str) or not name.strip():
        raise ValidationError('Nome é obrigatório')
    return name


def check_active(active):
    if not isinstance(active, bool):
        raise ValidationError('Campo active deve ser booleano')
    return active


def check_new_password(password, message):
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(message)
    return password


def validate_user_create(data):
    data = require_payload(data)
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    if not name:
        raise ValidationError('Nome é obrigatório')
    if not email:
        raise ValidationError('Email é obrigatório')
    if not password:
        raise ValidationError('Senha é obrigatória')
    check_name(name)
    check_email(email)
    check_new_password(password, 'Senha deve ter no mínimo 4 caracteres')
    return {'name': name, 'email': email, 'password': password, 'role': data.get('role', ROLE_USER)}


def validate_login(data):
    data = require_payload(data)
    email = data.get('email')
    password = data.get('password')
    if not email or not password or not isinstance(email, str) or not isinstance(password, str):
        raise ValidationError('Email e senha são obrigatórios')
    return email, password


def serialize_user(user):
    return user.to_dict()


def serialize_user_list_item(user, task_count):
    return {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'role': user.role,
        'active': user.active,
        'created_at': str(user.created_at),
        'task_count': task_count,
    }
