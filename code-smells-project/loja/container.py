"""Montagem do grafo de dependências (repositórios → serviços), usado pelo composition root."""
from dataclasses import dataclass

from flask import current_app

from .repositories.pedido_repository import PedidoRepository
from .repositories.produto_repository import ProdutoRepository
from .repositories.usuario_repository import UsuarioRepository
from .services.notificacao_service import NotificacaoService
from .services.pedido_service import PedidoService
from .services.produto_service import ProdutoService
from .services.relatorio_service import RelatorioService, SistemaService
from .services.usuario_service import AuthService, UsuarioService

_EXTENSION_KEY = "loja.services"


@dataclass(frozen=True)
class Services:
    produtos: ProdutoService
    usuarios: UsuarioService
    auth: AuthService
    pedidos: PedidoService
    relatorios: RelatorioService
    sistema: SistemaService


def build_services(db, secret_key, token_max_age, notificacoes=None):
    """`db` é um callable que devolve a conexão da requisição (substituível em testes)."""
    produtos = ProdutoRepository(db)
    usuarios = UsuarioRepository(db)
    pedidos = PedidoRepository(db)
    return Services(
        produtos=ProdutoService(db, produtos),
        usuarios=UsuarioService(db, usuarios),
        auth=AuthService(usuarios, secret_key, token_max_age),
        pedidos=PedidoService(db, pedidos, produtos, usuarios, notificacoes or NotificacaoService()),
        relatorios=RelatorioService(pedidos),
        sistema=SistemaService(produtos, usuarios, pedidos),
    )


def register(app, services):
    app.extensions[_EXTENSION_KEY] = services


def current_services() -> Services:
    return current_app.extensions[_EXTENSION_KEY]
