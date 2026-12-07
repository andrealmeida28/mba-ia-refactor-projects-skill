from flask import jsonify, request

from ..container import current_services
from ..schemas.serializers import usuario_login_to_dict, usuario_to_dict
from ..schemas.validators import validate_login, validate_usuario


def listar_usuarios():
    usuarios = current_services().usuarios.listar()
    return jsonify({"dados": [usuario_to_dict(u) for u in usuarios], "sucesso": True}), 200


def buscar_usuario(usuario_id):
    usuario = current_services().usuarios.buscar_por_id(usuario_id)
    return jsonify({"dados": usuario_to_dict(usuario), "sucesso": True}), 200


def criar_usuario():
    dados = validate_usuario(request.get_json(silent=True))
    usuario_id = current_services().usuarios.criar(**dados)
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


def login():
    credenciais = validate_login(request.get_json(silent=True))
    usuario, token = current_services().auth.autenticar(**credenciais)
    return jsonify({
        "dados": usuario_login_to_dict(usuario),
        "token": token,
        "sucesso": True,
        "mensagem": "Login OK",
    }), 200
