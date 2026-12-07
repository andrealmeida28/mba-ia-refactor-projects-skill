from utils.errors import ValidationError

INVALID_BODY_MESSAGE = 'Dados inválidos'


def require_payload(data):
    """Corpo obrigatório e não vazio (regra original dos endpoints de criação)."""
    if not data or not isinstance(data, dict):
        raise ValidationError(INVALID_BODY_MESSAGE)
    return data


def require_object(data):
    """Corpo deve ser um objeto JSON; objeto vazio é aceito (atualizações parciais)."""
    if not isinstance(data, dict):
        raise ValidationError(INVALID_BODY_MESSAGE)
    return data
