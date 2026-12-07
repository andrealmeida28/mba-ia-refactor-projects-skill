from flask import jsonify, request

from controllers import services
from schemas.task_schema import (
    serialize_many,
    serialize_task,
    serialize_task_detail,
    serialize_task_list_item,
)


def list_tasks():
    tasks = services().tasks.list_tasks()
    return jsonify(serialize_many(tasks, serialize_task_list_item)), 200


def get_task(task_id):
    return jsonify(serialize_task_detail(services().tasks.get(task_id))), 200


def create_task():
    task = services().tasks.create(request.get_json())
    return jsonify(serialize_task(task)), 201


def update_task(task_id):
    task = services().tasks.update(task_id, request.get_json())
    return jsonify(serialize_task(task)), 200


def delete_task(task_id):
    services().tasks.delete(task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


def search_tasks():
    args = request.args
    tasks = services().tasks.search(
        text=args.get('q', ''),
        status=args.get('status', ''),
        priority=args.get('priority', ''),
        user_id=args.get('user_id', ''),
    )
    return jsonify([serialize_task(task) for task in tasks]), 200


def task_stats():
    return jsonify(services().tasks.stats()), 200
