import logging

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError

from utils.errors import AppError

db = SQLAlchemy()

log = logging.getLogger(__name__)


def commit_or_raise(error_message):
    """Confirma a unidade de trabalho; em falha, desfaz e devolve 500 com mensagem genérica."""
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        log.exception(error_message)
        raise AppError(error_message, 500)


def init_db(app):
    """Cria as tabelas que ainda não existem. Chamado explicitamente pela app factory."""
    import models  # noqa: F401  (registra os models no metadata)

    with app.app_context():
        db.create_all()
