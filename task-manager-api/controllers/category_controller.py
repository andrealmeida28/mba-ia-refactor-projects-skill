from flask import jsonify, request

from controllers import services
from schemas.category_schema import serialize_category


def list_categories():
    rows = services().categories.list_with_task_counts()
    return jsonify([serialize_category(category, count) for category, count in rows]), 200


def create_category():
    category = services().categories.create(request.get_json())
    return jsonify(serialize_category(category)), 201


def update_category(category_id):
    category = services().categories.update(category_id, request.get_json())
    return jsonify(serialize_category(category)), 200


def delete_category(category_id):
    services().categories.delete(category_id)
    return jsonify({'message': 'Categoria deletada'}), 200
