from database import db
from utils.constants import (
    DEFAULT_PRIORITY,
    FINAL_STATUSES,
    MAX_PRIORITY,
    MIN_PRIORITY,
    STATUS_PENDING,
    VALID_STATUSES,
)
from utils.helpers import utcnow


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'created_at': str(self.created_at),
            'updated_at': str(self.updated_at),
            'due_date': str(self.due_date) if self.due_date else None,
            'tags': self.tags.split(',') if self.tags else [],
        }

    def set_tags(self, tags):
        """Aceita lista (gravada separada por vírgula) ou texto já formatado."""
        self.tags = ','.join(tags) if isinstance(tags, list) else tags

    @staticmethod
    def validate_status(status):
        return status in VALID_STATUSES

    @staticmethod
    def validate_priority(priority):
        return MIN_PRIORITY <= priority <= MAX_PRIORITY

    def is_overdue(self, now=None):
        """Regra única de atraso: tem prazo, o prazo passou e a tarefa não está finalizada."""
        now = now or utcnow()
        return self.due_date is not None and self.due_date < now and self.status not in FINAL_STATUSES

    @classmethod
    def overdue_condition(cls, now):
        """Mesma regra de `is_overdue`, como filtro SQL."""
        return db.and_(
            cls.due_date.isnot(None),
            cls.due_date < now,
            db.or_(cls.status.is_(None), cls.status.notin_(FINAL_STATUSES)),
        )
