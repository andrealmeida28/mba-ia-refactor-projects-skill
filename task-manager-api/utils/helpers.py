"""Helpers genéricos, sem regra de domínio."""
import re
from datetime import datetime, timezone

from utils.constants import COLOR_HEX_LENGTH

EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$')


def utcnow():
    """Agora em UTC, sem tzinfo (compatível com as colunas DateTime existentes)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def validate_email(email):
    return isinstance(email, str) and EMAIL_PATTERN.match(email) is not None


def is_valid_color(color):
    return isinstance(color, str) and len(color) == COLOR_HEX_LENGTH and color.startswith('#')


def calculate_percentage(part, total):
    if total == 0:
        return 0
    return round((part / total) * 100, 2)
