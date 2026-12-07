"""Configuração da aplicação, lida exclusivamente de variáveis de ambiente."""
import logging
import os
import secrets

log = logging.getLogger(__name__)


def _env_bool(nome, padrao=False):
    valor = os.environ.get(nome)
    if valor is None:
        return padrao
    return valor.strip().lower() in ("1", "true", "yes", "on")


class Settings:
    """Valores padrão seguros: debug desligado e segredo aleatório por processo."""

    ENV = os.environ.get("APP_ENV", "development")
    SECRET_KEY = os.environ.get("SECRET_KEY") or ""
    DEBUG = _env_bool("APP_DEBUG", False)
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
    TOKEN_MAX_AGE = int(os.environ.get("TOKEN_MAX_AGE", str(8 * 60 * 60)))
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

    @classmethod
    def resolve_secret_key(cls):
        """Exige SECRET_KEY em produção; em desenvolvimento gera uma chave aleatória."""
        if cls.SECRET_KEY:
            return cls.SECRET_KEY
        if cls.ENV == "production":
            raise RuntimeError("SECRET_KEY é obrigatória quando APP_ENV=production")
        log.warning("SECRET_KEY não definida: usando chave aleatória (tokens expiram ao reiniciar)")
        cls.SECRET_KEY = secrets.token_hex(32)
        return cls.SECRET_KEY
