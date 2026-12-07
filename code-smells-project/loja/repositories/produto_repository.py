"""Acesso a dados de produtos (somente consultas parametrizadas)."""
from ..models.entities import Produto

_COLUNAS = "id, nome, descricao, preco, estoque, categoria, ativo, criado_em"


def _to_entity(row):
    return Produto(**{k: row[k] for k in row.keys()}) if row else None


class ProdutoRepository:
    def __init__(self, db):
        self._db = db  # provedor da conexão da requisição, injetado pelo composition root

    def list_all(self):
        rows = self._db().execute(f"SELECT {_COLUNAS} FROM produtos").fetchall()
        return [_to_entity(r) for r in rows]

    def get(self, produto_id):
        row = self._db().execute(f"SELECT {_COLUNAS} FROM produtos WHERE id = ?", (produto_id,)).fetchone()
        return _to_entity(row)

    def get_many(self, ids):
        ids = list(ids)
        if not ids:
            return {}
        marcadores = ", ".join("?" for _ in ids)
        rows = self._db().execute(
            f"SELECT {_COLUNAS} FROM produtos WHERE id IN ({marcadores})", ids
        ).fetchall()
        return {r["id"]: _to_entity(r) for r in rows}

    def search(self, termo=None, categoria=None, preco_min=None, preco_max=None):
        clausulas, params = [], []
        if termo:
            clausulas.append("(nome LIKE ? OR descricao LIKE ?)")
            params += [f"%{termo}%", f"%{termo}%"]
        if categoria:
            clausulas.append("categoria = ?")
            params.append(categoria)
        if preco_min is not None:
            clausulas.append("preco >= ?")
            params.append(preco_min)
        if preco_max is not None:
            clausulas.append("preco <= ?")
            params.append(preco_max)
        where = " WHERE " + " AND ".join(clausulas) if clausulas else ""
        rows = self._db().execute(f"SELECT {_COLUNAS} FROM produtos{where}", params).fetchall()
        return [_to_entity(r) for r in rows]

    def create(self, nome, descricao, preco, estoque, categoria):
        cur = self._db().execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            (nome, descricao, preco, estoque, categoria),
        )
        return cur.lastrowid

    def update(self, produto_id, nome, descricao, preco, estoque, categoria):
        self._db().execute(
            "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
            (nome, descricao, preco, estoque, categoria, produto_id),
        )

    def delete(self, produto_id):
        self._db().execute("DELETE FROM produtos WHERE id = ?", (produto_id,))

    def deactivate(self, produto_id):
        self._db().execute("UPDATE produtos SET ativo = 0 WHERE id = ?", (produto_id,))

    def has_sales(self, produto_id):
        row = self._db().execute(
            "SELECT 1 FROM itens_pedido WHERE produto_id = ? LIMIT 1", (produto_id,)
        ).fetchone()
        return row is not None

    def decrement_stock(self, produto_id, quantidade):
        """Baixa condicional: só debita se houver estoque. Devolve False se não debitou."""
        cur = self._db().execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
            (quantidade, produto_id, quantidade),
        )
        return cur.rowcount == 1

    def count(self):
        return self._db().execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
