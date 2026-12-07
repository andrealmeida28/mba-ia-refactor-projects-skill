"""Casos de uso de categorias."""
from sqlalchemy import func

from database import commit_or_raise, db
from models.category import Category
from models.task import Task
from schemas.category_schema import check_color, validate_category_create
from schemas.common import require_object
from utils.errors import NotFoundError

CATEGORY_NOT_FOUND = 'Categoria não encontrada'


class CategoryService:
    def list_with_task_counts(self):
        return (
            db.session.query(Category, func.count(Task.id))
            .outerjoin(Task, Task.category_id == Category.id)
            .group_by(Category.id)
            .order_by(Category.id)
            .all()
        )

    def get(self, category_id):
        category = db.session.get(Category, category_id)
        if category is None:
            raise NotFoundError(CATEGORY_NOT_FOUND)
        return category

    def create(self, data):
        category = Category(**validate_category_create(data))
        db.session.add(category)
        commit_or_raise('Erro ao criar categoria')
        return category

    def update(self, category_id, data):
        category = self.get(category_id)
        data = require_object(data)
        if 'color' in data:
            check_color(data['color'])
        for field in ('name', 'description', 'color'):
            if field in data:
                setattr(category, field, data[field])
        commit_or_raise('Erro ao atualizar')
        return category

    def delete(self, category_id):
        category = self.get(category_id)
        db.session.delete(category)
        commit_or_raise('Erro ao deletar')
