"""Casos de uso de produtos."""
import logging

from ..database.connection import transaction
from ..errors import NotFoundError

log = logging.getLogger(__name__)


class ProdutoService:
    def __init__(self, db, produtos):
        self._db = db
        self._produtos = produtos

    def listar(self):
        return self._produtos.list_all()

    def buscar_por_id(self, produto_id):
        produto = self._produtos.get(produto_id)
        if produto is None:
            raise NotFoundError("Produto não encontrado")
        return produto

    def pesquisar(self, termo, categoria, preco_min, preco_max):
        return self._produtos.search(termo, categoria, preco_min, preco_max)

    def criar(self, dados):
        with transaction(self._db()):
            produto_id = self._produtos.create(**dados)
        log.info("Produto criado com ID %s", produto_id)
        return produto_id

    def atualizar(self, produto_id, dados):
        with transaction(self._db()):
            self.buscar_por_id(produto_id)
            self._produtos.update(produto_id, **dados)

    def remover(self, produto_id):
        """Produto já vendido é desativado (ativo = 0) para preservar o histórico de pedidos;
        produto sem vendas é removido fisicamente, como antes."""
        with transaction(self._db()):
            self.buscar_por_id(produto_id)
            if self._produtos.has_sales(produto_id):
                self._produtos.deactivate(produto_id)
                log.info("Produto %s desativado (possui vendas)", produto_id)
            else:
                self._produtos.delete(produto_id)
                log.info("Produto %s removido", produto_id)
