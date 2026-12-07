import logging
import sqlite3

from flask import jsonify

from ..container import current_services
from ..models.constants import API_VERSION

log = logging.getLogger(__name__)


def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": API_VERSION,
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    })


def health_check():
    try:
        counts = current_services().sistema.contagens()
    except sqlite3.Error:
        log.exception("Health check: banco indisponível")
        return jsonify({"status": "erro", "detalhes": "Banco de dados indisponível"}), 500
    return jsonify({"status": "ok", "database": "connected", "counts": counts, "versao": API_VERSION}), 200
