from flask import jsonify, request

from ..container import current_services
from ..schemas.serializers import pedido_to_dict
from ..schemas.validators import validate_pedido, validate_status


def criar_pedido():
    dados = validate_pedido(request.get_json(silent=True))
    resultado = current_services().pedidos.criar(**dados)
    return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


def listar_pedidos_usuario(usuario_id):
    pedidos = current_services().pedidos.listar(usuario_id)
    return jsonify({"dados": [pedido_to_dict(p) for p in pedidos], "sucesso": True}), 200


def listar_todos_pedidos():
    pedidos = current_services().pedidos.listar()
    return jsonify({"dados": [pedido_to_dict(p) for p in pedidos], "sucesso": True}), 200


def atualizar_status_pedido(pedido_id):
    status = validate_status(request.get_json(silent=True))
    current_services().pedidos.atualizar_status(pedido_id, status)
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
