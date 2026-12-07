"""Constantes de domínio (antes literais espalhados pelos controllers e models)."""

API_VERSION = "1.0.0"

CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
CATEGORIA_PADRAO = "geral"

NOME_PRODUTO_MIN = 2
NOME_PRODUTO_MAX = 200

TIPO_ADMIN = "admin"
TIPO_CLIENTE = "cliente"


class StatusPedido:
    PENDENTE = "pendente"
    APROVADO = "aprovado"
    ENVIADO = "enviado"
    ENTREGUE = "entregue"
    CANCELADO = "cancelado"

    TODOS = (PENDENTE, APROVADO, ENVIADO, ENTREGUE, CANCELADO)


# Faixas de desconto do relatório de vendas: (faturamento acima de, taxa), da maior para a menor.
FAIXAS_DESCONTO = (
    (10000, 0.10),
    (5000, 0.05),
    (1000, 0.02),
)
