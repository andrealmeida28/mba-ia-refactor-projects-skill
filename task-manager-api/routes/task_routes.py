from flask import Blueprint

from controllers import task_controller as controller
from middlewares.auth import auth_required

task_bp = Blueprint('tasks', __name__)


@task_bp.get('/tasks')
@auth_required
def get_tasks():
    return controller.list_tasks()


@task_bp.get('/tasks/<int:task_id>')
@auth_required
def get_task(task_id):
    return controller.get_task(task_id)


@task_bp.post('/tasks')
@auth_required
def create_task():
    return controller.create_task()


@task_bp.put('/tasks/<int:task_id>')
@auth_required
def update_task(task_id):
    return controller.update_task(task_id)


@task_bp.delete('/tasks/<int:task_id>')
@auth_required
def delete_task(task_id):
    return controller.delete_task(task_id)


@task_bp.get('/tasks/search')
@auth_required
def search_tasks():
    return controller.search_tasks()


@task_bp.get('/tasks/stats')
@auth_required
def task_stats():
    return controller.task_stats()
