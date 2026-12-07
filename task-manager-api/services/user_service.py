"""Casos de uso de usuários: cadastro, atualização, exclusão e autenticação."""
import logging

from sqlalchemy import func

from database import commit_or_raise, db
from models.task import Task
from models.user import User
from schemas.common import require_payload
from schemas.user_schema import (
    check_active,
    check_email,
    check_name,
    check_new_password,
    check_role,
    validate_login,
    validate_user_create,
)
from utils.constants import ROLE_USER
from utils.errors import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)

log = logging.getLogger(__name__)

USER_NOT_FOUND = 'Usuário não encontrado'
EMAIL_TAKEN = 'Email já cadastrado'
INVALID_CREDENTIALS = 'Credenciais inválidas'
FORBIDDEN = 'Permissão insuficiente'


class UserService:
    # ---------- consultas ----------

    def list_with_task_counts(self):
        """Lista (usuário, quantidade de tarefas) com uma única consulta agregada."""
        return (
            db.session.query(User, func.count(Task.id))
            .outerjoin(Task, Task.user_id == User.id)
            .group_by(User.id)
            .order_by(User.id)
            .all()
        )

    def get(self, user_id):
        user = db.session.get(User, user_id)
        if user is None:
            raise NotFoundError(USER_NOT_FOUND)
        return user

    def tasks_of(self, user_id):
        return Task.query.filter_by(user_id=user_id).all()

    # ---------- escrita ----------

    def create(self, data, actor=None):
        payload = validate_user_create(data)
        if User.query.filter_by(email=payload['email']).first():
            raise ConflictError(EMAIL_TAKEN)
        role = check_role(payload['role'])
        if role != ROLE_USER and not (actor and actor.is_admin()):
            raise ForbiddenError('Apenas administradores podem atribuir este role')

        user = User(name=payload['name'], email=payload['email'], role=role)
        user.set_password(payload['password'])
        db.session.add(user)
        commit_or_raise('Erro ao criar usuário')
        log.info('Usuário criado: id=%s', user.id)
        return user

    def update(self, user_id, data, actor):
        user = self.get(user_id)
        data = require_payload(data)
        if not actor.is_admin():
            if actor.id != user.id:
                raise ForbiddenError(FORBIDDEN)
            if 'role' in data or 'active' in data:
                raise ForbiddenError('Apenas administradores podem alterar role ou active')

        changes = {}
        if 'name' in data:
            changes['name'] = check_name(data['name'])
        if 'email' in data:
            email = check_email(data['email'])
            existing = User.query.filter_by(email=email).first()
            if existing and existing.id != user_id:
                raise ConflictError(EMAIL_TAKEN)
            changes['email'] = email
        if 'password' in data:
            changes['password'] = check_new_password(data['password'], 'Senha muito curta')
        if 'role' in data:
            changes['role'] = check_role(data['role'])
        if 'active' in data:
            changes['active'] = check_active(data['active'])

        password = changes.pop('password', None)
        for field, value in changes.items():
            setattr(user, field, value)
        if password is not None:
            user.set_password(password)

        commit_or_raise('Erro ao atualizar')
        log.info('Usuário atualizado: id=%s', user.id)
        return user

    def delete(self, user_id):
        """Remove o usuário e suas tarefas na mesma transação (política original)."""
        user = self.get(user_id)
        for task in Task.query.filter_by(user_id=user_id).all():
            db.session.delete(task)
        db.session.delete(user)
        commit_or_raise('Erro ao deletar')
        log.info('Usuário deletado: id=%s', user_id)

    # ---------- autenticação ----------

    def authenticate(self, data):
        email, password = validate_login(data)
        user = User.query.filter_by(email=email).first()
        if user is None:
            raise UnauthorizedError(INVALID_CREDENTIALS)

        had_legacy_hash = user.has_legacy_password_hash()
        if not user.check_password(password):
            raise UnauthorizedError(INVALID_CREDENTIALS)
        if had_legacy_hash:
            commit_or_raise('Erro ao atualizar credenciais')
            log.info('Hash de senha legado migrado: user_id=%s', user.id)

        if not user.active:
            raise ForbiddenError('Usuário inativo')
        return user
