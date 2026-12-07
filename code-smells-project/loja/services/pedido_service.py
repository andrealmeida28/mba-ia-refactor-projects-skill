"""Casos de uso de pedidos: criação atômica, listagem e mudança de status."""
from collections import defaultdict

from ..database.connection import transaction
from ..errors import NotFoundError, ValidationError
from ..models.constants import StatusPedido


class PedidoService:
    def __init__(self, db, pedidos, produtos, usuarios, notificacoes):
        self._db = db
        self._pedidos = pedidos
        self._produtos = produtos
        self._usuarios = usuarios
        self._notificacoes = notificacoes

    def criar(self, usuario_id, itens):
        """Valida tudo e grava pedido, itens e baixa de estoque em uma única transação."""
        with transaction(self._db()):
            if not self._usuarios.exists(usuario_id):
                raise ValidationError("Usuário não encontrado")

            produtos = self._produtos.get_many(i["produto_id"] for i in itens)
            reservado = defaultdict(int)
            total = 0
            for item in itens:
                produto = produtos.get(item["produto_id"])
                if produto is None or not produto.disponivel:
                    raise ValidationError("Produto " + str(item["produto_id"]) + " não encontrado")
                reservado[produto.id] += item["quantidade"]
                if not produto.tem_estoque(reservado[produto.id]):
                    raise ValidationError("Estoque insuficiente para " + produto.nome)
                total = total + (produto.preco * item["quantidade"])

            pedido_id = self._pedidos.create(usuario_id, StatusPedido.PENDENTE, total)
            for item in itens:
                produto = produtos[item["produto_id"]]
                self._pedidos.add_item(pedido_id, produto.id, item["quantidade"], produto.preco)
                if not self._produtos.decrement_stock(produto.id, item["quantidade"]):
                    raise ValidationError("Estoque insuficiente para " + produto.nome)

        self._notificacoes.pedido_criado(pedido_id, usuario_id)
        return {"pedido_id": pedido_id, "total": total}

    def listar(self, usuario_id=None):
        return self._pedidos.list(usuario_id)

    def atualizar_status(self, pedido_id, status):
        with transaction(self._db()):
            if not self._pedidos.exists(pedido_id):
                raise NotFoundError("Pedido não encontrado")
            self._pedidos.update_status(pedido_id, status)
        self._notificacoes.status_alterado(pedido_id, status)
