"""Composition root: create_app() monta configuração, banco, serviços, rotas e handlers."""
import logging

import click
from flask import Flask
from flask_cors import CORS

from . import container
from .config.settings import Settings
from .database import connection, schema
from .middlewares.error_handler import register_error_handlers
from .routes import BLUEPRINTS


def create_app(settings=Settings):
    logging.basicConfig(
        level=settings.LOG_LEVEL,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    app = Flask(__name__)
    app.config.from_object(settings)
    app.config["SECRET_KEY"] = settings.resolve_secret_key()
    CORS(app, origins=settings.CORS_ORIGINS)

    connection.init_app(app)
    container.register(app, container.build_services(
        db=connection.get_db,
        secret_key=app.config["SECRET_KEY"],
        token_max_age=app.config["TOKEN_MAX_AGE"],
    ))

    with app.app_context():
        schema.initialize(connection.get_db())

    for bp in BLUEPRINTS:
        app.register_blueprint(bp)
    register_error_handlers(app)
    _register_cli(app)
    return app


def _register_cli(app):
    @app.cli.command("reset-db")
    @click.confirmation_option(prompt="Apagar TODOS os dados do banco?")
    def reset_db_command():
        """Apaga todos os dados (substitui o antigo POST /admin/reset-db)."""
        schema.reset(connection.get_db())
        click.echo("Banco de dados resetado. O seed será recriado no próximo boot.")
