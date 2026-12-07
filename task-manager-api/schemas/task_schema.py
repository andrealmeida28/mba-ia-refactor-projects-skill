"""Validação de entrada e serialização de saída de tarefas."""
from datetime import datetime

from models.task import Task
from utils.constants import DATE_FORMAT, MAX_TITLE_LENGTH, MIN_TITLE_LENGTH
from utils.errors import ValidationError
from utils.helpers import utcnow

INVALID_DATE_MESSAGE = 'Formato de data inválido'
INVALID_DATE_ON_CREATE_MESSAGE = 'Formato de data inválido. Use YYYY-MM-DD'


# ---------- validação ----------

def check_title(title):
    if not isinstance(title, str):
        raise ValidationError('Título inválido')
    if len(title) < MIN_TITLE_LENGTH:
        raise ValidationError('Título muito curto')
    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError('Título muito longo')
    return title


def check_status(status):
    if not Task.validate_status(status):
        raise ValidationError('Status inválido')
    return status


def check_priority(priority):
    if isinstance(priority, bool) or not isinstance(priority, int) or not Task.validate_priority(priority):
        raise ValidationError('Prioridade deve ser entre 1 e 5')
    return priority


def parse_due_date(value, message=INVALID_DATE_MESSAGE):
    if not isinstance(value, str):
        raise ValidationError(message)
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except ValueError:
        raise ValidationError(message)


def parse_int_filter(value, message):
    try:
        return int(value)
    except ValueError:
        raise ValidationError(message)


# ---------- serialização ----------

def serialize_task(task):
    return task.to_dict()


def serialize_task_detail(task, now=None):
    data = task.to_dict()
    data['overdue'] = task.is_overdue(now)
    return data


def serialize_task_list_item(task, now=None):
    data = serialize_task_detail(task, now)
    data['user_name'] = task.user.name if task.user else None
    data['category_name'] = task.category.name if task.category else None
    return data


def serialize_user_task(task, now=None):
    """Formato resumido de GET /users/<id>/tasks."""
    return {
        'id': task.id,
        'title': task.title,
        'description': task.description,
        'status': task.status,
        'priority': task.priority,
        'created_at': str(task.created_at),
        'due_date': str(task.due_date) if task.due_date else None,
        'overdue': task.is_overdue(now),
    }


def serialize_many(tasks, serializer):
    now = utcnow()
    return [serializer(task, now) for task in tasks]
