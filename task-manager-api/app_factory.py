"""Composition root: monta a aplicação e injeta as dependências."""
import logging
import secrets
from types import SimpleNamespace

from flask import Flask
from flask_cors import CORS

from config import Config
from database import db, init_db

log = logging.getLogger(__name__)


def create_app(config_object=Config, overrides=None):
    app = Flask(__name__)
    app.config.from_object(config_object)
    if overrides:
        app.config.update(overrides)

    _configure_logging(app)
    _ensure_secret_key(app)

    CORS(app, origins=app.config['CORS_ORIGINS'])
    db.init_app(app)

    app.extensions['services'] = _build_services(app.config)

    from middlewares.error_handler import register_error_handlers
    register_error_handlers(app)
    _register_blueprints(app)

    init_db(app)
    return app


def _build_services(config):
    from services.category_service import CategoryService
    from services.notification_service import NotificationService
    from services.report_service import ReportService
    from services.task_service import TaskService
    from services.user_service import UserService

    notifier = NotificationService.from_config(config)
    return SimpleNamespace(
        tasks=TaskService(notifier),
        users=UserService(),
        categories=CategoryService(),
        reports=ReportService(),
    )


def _register_blueprints(app):
    from routes.category_routes import category_bp
    from routes.report_routes import report_bp
    from routes.system_routes import system_bp
    from routes.task_routes import task_bp
    from routes.user_routes import user_bp

    for blueprint in (system_bp, task_bp, user_bp, report_bp, category_bp):
        app.register_blueprint(blueprint)


def _configure_logging(app):
    root = logging.getLogger()
    if not root.handlers:
        logging.basicConfig(format='%(asctime)s %(levelname)s %(name)s: %(message)s')
    root.setLevel(app.config['LOG_LEVEL'])


def _ensure_secret_key(app):
    if app.config.get('SECRET_KEY'):
        return
    if app.config['ENV'] == 'production':
        raise RuntimeError('SECRET_KEY é obrigatória quando APP_ENV=production')
    app.config['SECRET_KEY'] = secrets.token_hex(32)
    log.warning('SECRET_KEY não definida: usando chave aleatória deste processo (apenas desenvolvimento).')
