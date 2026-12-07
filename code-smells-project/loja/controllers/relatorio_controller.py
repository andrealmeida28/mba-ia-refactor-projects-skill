from flask import jsonify

from ..container import current_services


def relatorio_vendas():
    return jsonify({"dados": current_services().relatorios.vendas(), "sucesso": True}), 200
