"""Configuração da aplicação, lida do ambiente (Twelve-Factor III).

Valores locais podem ficar em um arquivo `.env` (ver `.env.example`), carregado pelo
python-dotenv. Nenhum segredo tem valor padrão fixo no código.
"""
import os

from dotenv import load_dotenv

load_dotenv()


def _env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ('1', 'true', 'yes', 'on')


class Config:
    ENV = os.getenv('APP_ENV', 'development')

    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///tasks.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Obrigatória em produção; em desenvolvimento, se ausente, a app factory gera uma chave
    # aleatória por processo (tokens deixam de valer a cada reinício).
    SECRET_KEY = os.getenv('SECRET_KEY')
    TOKEN_MAX_AGE = int(os.getenv('TOKEN_MAX_AGE', str(60 * 60 * 24)))

    DEBUG = _env_bool('FLASK_DEBUG', False)
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', '5000'))

    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    # Notificações por e-mail ficam desligadas enquanto o SMTP não for configurado.
    SMTP_HOST = os.getenv('SMTP_HOST', '')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USER = os.getenv('SMTP_USER', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    SMTP_SENDER = os.getenv('SMTP_SENDER', '')
