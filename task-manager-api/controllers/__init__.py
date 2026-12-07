from flask import current_app


def services():
    """Serviços montados pelo composition root (app_factory.create_app)."""
    return current_app.extensions['services']
