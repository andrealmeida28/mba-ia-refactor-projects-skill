from flask import Blueprint

from controllers import category_controller as controller
from middlewares.auth import auth_required

category_bp = Blueprint('categories', __name__)


@category_bp.get('/categories')
@auth_required
def get_categories():
    return controller.list_categories()


@category_bp.post('/categories')
@auth_required
def create_category():
    return controller.create_category()


@category_bp.put('/categories/<int:cat_id>')
@auth_required
def update_category(cat_id):
    return controller.update_category(cat_id)


@category_bp.delete('/categories/<int:cat_id>')
@auth_required
def delete_category(cat_id):
    return controller.delete_category(cat_id)
