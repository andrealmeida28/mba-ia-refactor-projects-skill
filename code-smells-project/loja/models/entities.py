"""Entidades do domínio e suas regras próprias."""
from dataclasses import dataclass, field
from typing import Optional

from .constants import FAIXAS_DESCONTO, TIPO_ADMIN


@dataclass
class Produto:
    id: int
    nome: str
    descricao: str
    preco: float
    estoque: int
    categoria: str
    ativo: int
    criado_em: Optional[str]

    @property
    def disponivel(self):
        return bool(self.ativo)

    def tem_estoque(self, quantidade):
        return self.estoque >= quantidade


@dataclass
class Usuario:
    id: int
    nome: str
    email: str
    senha_hash: str
    tipo: str
    criado_em: Optional[str]

    @property
    def is_admin(self):
        return self.tipo == TIPO_ADMIN


@dataclass
class ItemPedido:
    produto_id: int
    produto_nome: str
    quantidade: int
    preco_unitario: float


@dataclass
class Pedido:
    id: int
    usuario_id: int
    status: str
    total: float
    criado_em: Optional[str]
    itens: list = field(default_factory=list)


def calcular_desconto(faturamento):
    """Política de desconto por faixa de faturamento."""
    for limite, taxa in FAIXAS_DESCONTO:
        if faturamento > limite:
            return faturamento * taxa
    return 0
