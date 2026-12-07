from flask import jsonify, request

from controllers import services
from middlewares.auth import current_user, issue_token
from schemas.task_schema import serialize_many, serialize_task, serialize_user_task
from schemas.user_schema import serialize_user, serialize_user_list_item


def list_users():
    rows = services().users.list_with_task_counts()
    return jsonify([serialize_user_list_item(user, count) for user, count in rows]), 200


def get_user(user_id):
    user_service = services().users
    data = serialize_user(user_service.get(user_id))
    data['tasks'] = [serialize_task(task) for task in user_service.tasks_of(user_id)]
    return jsonify(data), 200


def create_user():
    user = services().users.create(request.get_json(), actor=current_user())
    return jsonify(serialize_user(user)), 201


def update_user(user_id):
    user = services().users.update(user_id, request.get_json(), actor=current_user())
    return jsonify(serialize_user(user)), 200


def delete_user(user_id):
    services().users.delete(user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


def list_user_tasks(user_id):
    user_service = services().users
    user_service.get(user_id)
    return jsonify(serialize_many(user_service.tasks_of(user_id), serialize_user_task)), 200


def login():
    user = services().users.authenticate(request.get_json())
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': serialize_user(user),
        'token': issue_token(user),
    }), 200
