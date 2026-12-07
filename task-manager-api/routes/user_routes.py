from flask import Blueprint

from controllers import user_controller as controller
from middlewares.auth import admin_required, auth_required, optional_auth

user_bp = Blueprint('users', __name__)


@user_bp.get('/users')
@auth_required
def get_users():
    return controller.list_users()


@user_bp.get('/users/<int:user_id>')
@auth_required
def get_user(user_id):
    return controller.get_user(user_id)


@user_bp.post('/users')
@optional_auth  # cadastro público; apenas admin autenticado atribui role diferente de "user"
def create_user():
    return controller.create_user()


@user_bp.put('/users/<int:user_id>')
@auth_required  # o próprio usuário ou admin; role/active só por admin (regra no service)
def update_user(user_id):
    return controller.update_user(user_id)


@user_bp.delete('/users/<int:user_id>')
@admin_required
def delete_user(user_id):
    return controller.delete_user(user_id)


@user_bp.get('/users/<int:user_id>/tasks')
@auth_required
def get_user_tasks(user_id):
    return controller.list_user_tasks(user_id)


@user_bp.post('/login')
def login():
    return controller.login()
