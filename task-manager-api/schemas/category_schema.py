"""Validação de entrada e serialização de saída de categorias."""
from schemas.common import require_payload
from utils.constants import DEFAULT_COLOR
from utils.errors import ValidationError
from utils.helpers import is_valid_color


def check_color(color):
    # `null` continua aceito, como no comportamento original.
    if color is not None and not is_valid_color(color):
        raise ValidationError('Cor inválida. Use o formato #RRGGBB')
    return color


def validate_category_create(data):
    data = require_payload(data)
    name = data.get('name')
    if not name:
        raise ValidationError('Nome é obrigatório')
    return {
        'name': name,
        'description': data.get('description', ''),
        'color': check_color(data.get('color', DEFAULT_COLOR)),
    }


def serialize_category(category, task_count=None):
    data = category.to_dict()
    if task_count is not None:
        data['task_count'] = task_count
    return data
