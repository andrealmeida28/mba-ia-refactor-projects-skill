"""Acesso a dados de pedidos e itens (consultas parametrizadas, sem N+1)."""
from ..models.constants import StatusPedido
from ..models.entities import ItemPedido, Pedido

_SELECT_PEDIDOS = "SELECT id, usuario_id, status, total, criado_em FROM pedidos"


class PedidoRepository:
    def __init__(self, db):
        self._db = db

    def list(self, usuario_id=None):
        """Pedidos com itens em 2 consultas (antes: 1 + N + M)."""
        conn = self._db()
        if usuario_id is None:
            rows = conn.execute(_SELECT_PEDIDOS).fetchall()
        else:
            rows = conn.execute(f"{_SELECT_PEDIDOS} WHERE usuario_id = ?", (usuario_id,)).fetchall()
        pedidos = [Pedido(**{k: r[k] for k in r.keys()}) for r in rows]
        if not pedidos:
            return pedidos

        por_id = {p.id: p for p in pedidos}
        marcadores = ", ".join("?" for _ in por_id)
        itens = conn.execute(
            f"""
            SELECT i.pedido_id, i.produto_id, i.quantidade, i.preco_unitario,
                   COALESCE(p.nome, 'Desconhecido') AS produto_nome
            FROM itens_pedido i
            LEFT JOIN produtos p ON p.id = i.produto_id
            WHERE i.pedido_id IN ({marcadores})
            ORDER BY i.id
            """,
            list(por_id),
        ).fetchall()
        for i in itens:
            por_id[i["pedido_id"]].itens.append(
                ItemPedido(i["produto_id"], i["produto_nome"], i["quantidade"], i["preco_unitario"])
            )
        return pedidos

    def exists(self, pedido_id):
        return self._db().execute("SELECT 1 FROM pedidos WHERE id = ?", (pedido_id,)).fetchone() is not None

    def create(self, usuario_id, status, total):
        cur = self._db().execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)", (usuario_id, status, total)
        )
        return cur.lastrowid

    def add_item(self, pedido_id, produto_id, quantidade, preco_unitario):
        self._db().execute(
            "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
            (pedido_id, produto_id, quantidade, preco_unitario),
        )

    def update_status(self, pedido_id, status):
        self._db().execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id))

    def sales_summary(self):
        """Total de pedidos, faturamento e contagem por status em uma única consulta."""
        row = self._db().execute(
            """
            SELECT COUNT(*) AS total_pedidos,
                   COALESCE(SUM(total), 0) AS faturamento,
                   SUM(CASE WHEN status = ? THEN 1 ELSE 0 END) AS pendentes,
                   SUM(CASE WHEN status = ? THEN 1 ELSE 0 END) AS aprovados,
                   SUM(CASE WHEN status = ? THEN 1 ELSE 0 END) AS cancelados
            FROM pedidos
            """,
            (StatusPedido.PENDENTE, StatusPedido.APROVADO, StatusPedido.CANCELADO),
        ).fetchone()
        return {k: (row[k] or 0) for k in row.keys()}

    def count(self):
        return self._db().execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
