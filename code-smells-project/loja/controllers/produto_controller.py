from flask import jsonify, request

from ..container import current_services
from ..schemas.serializers import produto_to_dict
from ..schemas.validators import validate_busca, validate_produto


def listar_produtos():
    produtos = current_services().produtos.listar()
    return jsonify({"dados": [produto_to_dict(p) for p in produtos], "sucesso": True}), 200


def buscar_produto(produto_id):
    produto = current_services().produtos.buscar_por_id(produto_id)
    return jsonify({"dados": produto_to_dict(produto), "sucesso": True}), 200


def buscar_produtos():
    filtros = validate_busca(request.args)
    resultados = [produto_to_dict(p) for p in current_services().produtos.pesquisar(**filtros)]
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200


def criar_produto():
    dados = validate_produto(request.get_json(silent=True))
    produto_id = current_services().produtos.criar(dados)
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar_produto(produto_id):
    servico = current_services().produtos
    servico.buscar_por_id(produto_id)  # 404 antes da validação, como na versão anterior
    dados = validate_produto(request.get_json(silent=True))
    servico.atualizar(produto_id, dados)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar_produto(produto_id):
    current_services().produtos.remover(produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
