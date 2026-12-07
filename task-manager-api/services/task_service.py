"""Casos de uso de tarefas: regras de negócio e fronteira de transação."""
import logging

from sqlalchemy import func
from sqlalchemy.orm import selectinload

from database import commit_or_raise, db
from models.category import Category
from models.task import Task
from models.user import User
from schemas.common import require_payload
from schemas.task_schema import (
    INVALID_DATE_ON_CREATE_MESSAGE,
    check_priority,
    check_status,
    check_title,
    parse_due_date,
    parse_int_filter,
)
from utils.constants import (
    DEFAULT_PRIORITY,
    STATUS_CANCELLED,
    STATUS_DONE,
    STATUS_IN_PROGRESS,
    STATUS_PENDING,
)
from utils.errors import NotFoundError, ValidationError
from utils.helpers import calculate_percentage, utcnow

log = logging.getLogger(__name__)

TASK_NOT_FOUND = 'Task não encontrada'
USER_NOT_FOUND = 'Usuário não encontrado'
CATEGORY_NOT_FOUND = 'Categoria não encontrada'


class TaskService:
    def __init__(self, notifier):
        self.notifier = notifier

    # ---------- consultas ----------

    def list_tasks(self):
        return Task.query.options(selectinload(Task.user), selectinload(Task.category)).all()

    def get(self, task_id):
        task = db.session.get(Task, task_id)
        if task is None:
            raise NotFoundError(TASK_NOT_FOUND)
        return task

    def search(self, text='', status='', priority='', user_id=''):
        query = Task.query
        if text:
            query = query.filter(db.or_(Task.title.like(f'%{text}%'), Task.description.like(f'%{text}%')))
        if status:
            query = query.filter(Task.status == status)
        if priority:
            query = query.filter(Task.priority == parse_int_filter(priority, 'Prioridade inválida'))
        if user_id:
            query = query.filter(Task.user_id == parse_int_filter(user_id, 'user_id inválido'))
        return query.all()

    def stats(self):
        counts = dict(db.session.query(Task.status, func.count(Task.id)).group_by(Task.status).all())
        total = sum(counts.values())
        done = counts.get(STATUS_DONE, 0)
        overdue = Task.query.filter(Task.overdue_condition(utcnow())).count()
        return {
            'total': total,
            'pending': counts.get(STATUS_PENDING, 0),
            'in_progress': counts.get(STATUS_IN_PROGRESS, 0),
            'done': done,
            'cancelled': counts.get(STATUS_CANCELLED, 0),
            'overdue': overdue,
            'completion_rate': calculate_percentage(done, total),
        }

    # ---------- escrita ----------

    def create(self, data):
        data = require_payload(data)
        title = data.get('title')
        if not title:
            raise ValidationError('Título é obrigatório')
        check_title(title)
        status = check_status(data.get('status', STATUS_PENDING))
        priority = check_priority(data.get('priority', DEFAULT_PRIORITY))
        user_id = data.get('user_id')
        category_id = data.get('category_id')
        assignee = self._ensure_user(user_id) if user_id else None
        if category_id:
            self._ensure_category(category_id)

        task = Task(
            title=title,
            description=data.get('description', ''),
            status=status,
            priority=priority,
            user_id=user_id,
            category_id=category_id,
        )
        due_date = data.get('due_date')
        if due_date:
            task.due_date = parse_due_date(due_date, INVALID_DATE_ON_CREATE_MESSAGE)
        tags = data.get('tags')
        if tags:
            task.set_tags(tags)

        db.session.add(task)
        commit_or_raise('Erro ao criar task')
        log.info('Task criada: id=%s', task.id)
        if assignee:
            self.notifier.notify_task_assigned(assignee, task)
        return task

    def update(self, task_id, data):
        task = self.get(task_id)
        data = require_payload(data)
        changes = {}
        new_assignee = None

        if 'title' in data:
            changes['title'] = check_title(data['title'])
        if 'description' in data:
            changes['description'] = data['description']
        if 'status' in data:
            changes['status'] = check_status(data['status'])
        if 'priority' in data:
            changes['priority'] = check_priority(data['priority'])
        if 'user_id' in data:
            if data['user_id']:
                new_assignee = self._ensure_user(data['user_id'])
            changes['user_id'] = data['user_id']
        if 'category_id' in data:
            if data['category_id']:
                self._ensure_category(data['category_id'])
            changes['category_id'] = data['category_id']
        if 'due_date' in data:
            changes['due_date'] = parse_due_date(data['due_date']) if data['due_date'] else None

        previous_user_id = task.user_id
        for field, value in changes.items():
            setattr(task, field, value)
        if 'tags' in data:
            task.set_tags(data['tags'])
        task.updated_at = utcnow()

        commit_or_raise('Erro ao atualizar')
        log.info('Task atualizada: id=%s', task.id)
        if new_assignee and new_assignee.id != previous_user_id:
            self.notifier.notify_task_assigned(new_assignee, task)
        return task

    def delete(self, task_id):
        task = self.get(task_id)
        db.session.delete(task)
        commit_or_raise('Erro ao deletar')
        log.info('Task deletada: id=%s', task_id)

    # ---------- apoio ----------

    @staticmethod
    def _ensure_user(user_id):
        user = db.session.get(User, user_id)
        if user is None:
            raise NotFoundError(USER_NOT_FOUND)
        return user

    @staticmethod
    def _ensure_category(category_id):
        category = db.session.get(Category, category_id)
        if category is None:
            raise NotFoundError(CATEGORY_NOT_FOUND)
        return category
