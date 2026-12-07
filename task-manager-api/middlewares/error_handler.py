"""Tratamento centralizado de erros: toda falha vira JSON no formato {'error': mensagem}."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from database import db
from utils.errors import AppError

log = logging.getLogger(__name__)

INTERNAL_ERROR_MESSAGE = 'Erro interno'


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(err):
        return jsonify({'error': err.message}), err.status

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return jsonify({'error': err.description}), err.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        db.session.rollback()
        log.exception('Erro não tratado')
        return jsonify({'error': INTERNAL_ERROR_MESSAGE}), 500
