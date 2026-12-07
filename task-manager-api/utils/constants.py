"""Constantes de domínio: fonte única para status, papéis, faixas e limites."""

STATUS_PENDING = 'pending'
STATUS_IN_PROGRESS = 'in_progress'
STATUS_DONE = 'done'
STATUS_CANCELLED = 'cancelled'
VALID_STATUSES = (STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_CANCELLED)
# Tarefas nesses status nunca são consideradas atrasadas.
FINAL_STATUSES = (STATUS_DONE, STATUS_CANCELLED)

ROLE_USER = 'user'
ROLE_ADMIN = 'admin'
ROLE_MANAGER = 'manager'
VALID_ROLES = (ROLE_USER, ROLE_ADMIN, ROLE_MANAGER)

MIN_PRIORITY = 1
MAX_PRIORITY = 5
DEFAULT_PRIORITY = 3
# Prioridades de 1 até este valor contam como "alta prioridade" nos relatórios.
HIGH_PRIORITY_THRESHOLD = 2
# Rótulos usados em /reports/summary (tasks_by_priority).
PRIORITY_LABELS = {1: 'critical', 2: 'high', 3: 'medium', 4: 'low', 5: 'minimal'}

MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 200
MIN_PASSWORD_LENGTH = 4

DEFAULT_COLOR = '#000000'
COLOR_HEX_LENGTH = 7

DATE_FORMAT = '%Y-%m-%d'
RECENT_ACTIVITY_DAYS = 7
