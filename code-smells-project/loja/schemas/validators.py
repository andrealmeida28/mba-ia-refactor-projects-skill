"""Validação de entrada na fronteira HTTP. Cada função devolve dados limpos ou lança ValidationError.

As mensagens dos erros que já existiam na versão anterior foram preservadas.
"""
import re

from ..errors import ValidationError
from ..models.constants import (
    CATEGORIA_PADRAO,
    CATEGORIAS_VALIDAS,
    NOME_PRODUTO_MAX,
    NOME_PRODUTO_MIN,
    StatusPedido,
)

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _require_object(dados, mensagem="Dados inválidos"):
    if not isinstance(dados, dict) or not dados:
        raise ValidationError(mensagem)
    return dados


def validate_produto(dados):
    """Regras únicas para criação e atualização de produto."""
    _require_object(dados)
    for campo, mensagem in (("nome", "Nome é obrigatório"), ("preco", "Preço é obrigatório"),
                            ("estoque", "Estoque é obrigatório")):
        if campo not in dados:
            raise ValidationError(mensagem)

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", CATEGORIA_PADRAO)

    if not isinstance(nome, str):
        raise ValidationError("Nome deve ser um texto")
    if not isinstance(descricao, str):
        raise ValidationError("Descrição deve ser um texto")
    if not _is_number(preco):
        raise ValidationError("Preço deve ser numérico")
    if not _is_int(estoque):
        raise ValidationError("Estoque deve ser um número inteiro")
    if not isinstance(categoria, str):
        raise ValidationError("Categoria deve ser um texto")

    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if len(nome) < NOME_PRODUTO_MIN:
        raise ValidationError("Nome muito curto")
    if len(nome) > NOME_PRODUTO_MAX:
        raise ValidationError("Nome muito longo")
    if categoria not in CATEGORIAS_VALIDAS:
        raise ValidationError("Categoria inválida. Válidas: " + str(list(CATEGORIAS_VALIDAS)))

    return {"nome": nome, "descricao": descricao, "preco": preco, "estoque": estoque, "categoria": categoria}


def validate_busca(args):
    def _numero(nome):
        valor = args.get(nome)
        if valor in (None, ""):
            return None
        try:
            return float(valor)
        except ValueError:
            raise ValidationError(f"{nome} deve ser numérico") from None

    return {
        "termo": args.get("q", ""),
        "categoria": args.get("categoria") or None,
        "preco_min": _numero("preco_min"),
        "preco_max": _numero("preco_max"),
    }


def validate_usuario(dados):
    _require_object(dados)
    nome, email, senha = dados.get("nome", ""), dados.get("email", ""), dados.get("senha", "")
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    if not all(isinstance(v, str) for v in (nome, email, senha)):
        raise ValidationError("Nome, email e senha devem ser textos")
    if not _EMAIL_RE.match(email):
        raise ValidationError("Email inválido")
    return {"nome": nome, "email": email, "senha": senha}


def validate_login(dados):
    mensagem = "Email e senha são obrigatórios"
    if not isinstance(dados, dict):
        raise ValidationError(mensagem)
    email, senha = dados.get("email", ""), dados.get("senha", "")
    if not email or not senha or not isinstance(email, str) or not isinstance(senha, str):
        raise ValidationError(mensagem)
    return {"email": email, "senha": senha}


def validate_pedido(dados):
    _require_object(dados)
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])

    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    if not _is_int(usuario_id) or usuario_id < 1:
        raise ValidationError("Usuario ID inválido")
    if not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")
    if not isinstance(itens, list):
        raise ValidationError("Itens devem ser uma lista")

    limpos = []
    for item in itens:
        if not isinstance(item, dict):
            raise ValidationError("Item inválido")
        produto_id, quantidade = item.get("produto_id"), item.get("quantidade")
        if not _is_int(produto_id) or produto_id < 1:
            raise ValidationError("Item inválido: produto_id deve ser um inteiro positivo")
        if not _is_int(quantidade) or quantidade < 1:
            raise ValidationError("Item inválido: quantidade deve ser um inteiro positivo")
        limpos.append({"produto_id": produto_id, "quantidade": quantidade})
    return {"usuario_id": usuario_id, "itens": limpos}


def validate_status(dados):
    status = dados.get("status", "") if isinstance(dados, dict) else ""
    if status not in StatusPedido.TODOS:
        raise ValidationError("Status inválido")
    return status
