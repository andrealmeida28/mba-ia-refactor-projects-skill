"""Relatórios agregados, calculados no banco sempre que possível."""
from collections import Counter
from datetime import timedelta

from sqlalchemy import case, func

from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.constants import (
    HIGH_PRIORITY_THRESHOLD,
    PRIORITY_LABELS,
    RECENT_ACTIVITY_DAYS,
    STATUS_CANCELLED,
    STATUS_DONE,
    STATUS_IN_PROGRESS,
    STATUS_PENDING,
)
from utils.errors import NotFoundError
from utils.helpers import calculate_percentage, utcnow


class ReportService:
    def summary(self):
        now = utcnow()
        status_counts = dict(db.session.query(Task.status, func.count(Task.id)).group_by(Task.status).all())
        priority_counts = dict(db.session.query(Task.priority, func.count(Task.id)).group_by(Task.priority).all())

        overdue_tasks = Task.query.filter(Task.overdue_condition(now)).order_by(Task.id).all()
        recent_since = now - timedelta(days=RECENT_ACTIVITY_DAYS)

        return {
            'generated_at': str(utcnow()),
            'overview': {
                'total_tasks': Task.query.count(),
                'total_users': User.query.count(),
                'total_categories': Category.query.count(),
            },
            'tasks_by_status': {
                status: status_counts.get(status, 0)
                for status in (STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_CANCELLED)
            },
            'tasks_by_priority': {
                label: priority_counts.get(priority, 0) for priority, label in PRIORITY_LABELS.items()
            },
            'overdue': {
                'count': len(overdue_tasks),
                'tasks': [
                    {
                        'id': task.id,
                        'title': task.title,
                        'due_date': str(task.due_date),
                        'days_overdue': (now - task.due_date).days,
                    }
                    for task in overdue_tasks
                ],
            },
            'recent_activity': {
                'tasks_created_last_7_days': Task.query.filter(Task.created_at >= recent_since).count(),
                'tasks_completed_last_7_days': Task.query.filter(
                    Task.status == STATUS_DONE, Task.updated_at >= recent_since
                ).count(),
            },
            'user_productivity': self._user_productivity(),
        }

    @staticmethod
    def _user_productivity():
        completed = func.coalesce(func.sum(case((Task.status == STATUS_DONE, 1), else_=0)), 0)
        rows = (
            db.session.query(User.id, User.name, func.count(Task.id), completed)
            .outerjoin(Task, Task.user_id == User.id)
            .group_by(User.id)
            .order_by(User.id)
            .all()
        )
        return [
            {
                'user_id': user_id,
                'user_name': user_name,
                'total_tasks': total,
                'completed_tasks': done,
                'completion_rate': calculate_percentage(done, total),
            }
            for user_id, user_name, total, done in rows
        ]

    def user_report(self, user_id):
        user = db.session.get(User, user_id)
        if user is None:
            raise NotFoundError('Usuário não encontrado')

        tasks = Task.query.filter_by(user_id=user_id).all()
        now = utcnow()
        by_status = Counter(task.status for task in tasks)
        total = len(tasks)
        done = by_status.get(STATUS_DONE, 0)

        return {
            'user': {'id': user.id, 'name': user.name, 'email': user.email},
            'statistics': {
                'total_tasks': total,
                'done': done,
                'pending': by_status.get(STATUS_PENDING, 0),
                'in_progress': by_status.get(STATUS_IN_PROGRESS, 0),
                'cancelled': by_status.get(STATUS_CANCELLED, 0),
                'overdue': sum(1 for task in tasks if task.is_overdue(now)),
                'high_priority': sum(1 for task in tasks if task.priority <= HIGH_PRIORITY_THRESHOLD),
                'completion_rate': calculate_percentage(done, total),
            },
        }
