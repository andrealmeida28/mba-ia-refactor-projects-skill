"""Representação JSON das entidades (allowlist explícita de campos públicos)."""

_PRODUTO_FIELDS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")
_USUARIO_FIELDS = ("id", "nome", "email", "tipo", "criado_em")  # nunca inclui senha/hash
_USUARIO_LOGIN_FIELDS = ("id", "nome", "email", "tipo")


def _pick(entity, fields):
    return {f: getattr(entity, f) for f in fields}


def produto_to_dict(produto):
    return _pick(produto, _PRODUTO_FIELDS)


def usuario_to_dict(usuario):
    return _pick(usuario, _USUARIO_FIELDS)


def usuario_login_to_dict(usuario):
    return _pick(usuario, _USUARIO_LOGIN_FIELDS)


def pedido_to_dict(pedido):
    return {
        "id": pedido.id,
        "usuario_id": pedido.usuario_id,
        "status": pedido.status,
        "total": pedido.total,
        "criado_em": pedido.criado_em,
        "itens": [
            {
                "produto_id": i.produto_id,
                "produto_nome": i.produto_nome,
                "quantidade": i.quantidade,
                "preco_unitario": i.preco_unitario,
            }
            for i in pedido.itens
        ],
    }
