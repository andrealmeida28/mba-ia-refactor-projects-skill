"""Relatório de vendas e verificação de saúde."""
from ..models.entities import calcular_desconto


class RelatorioService:
    def __init__(self, pedidos):
        self._pedidos = pedidos

    def vendas(self):
        resumo = self._pedidos.sales_summary()
        faturamento = resumo["faturamento"]
        total_pedidos = resumo["total_pedidos"]
        desconto = calcular_desconto(faturamento)
        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento - desconto, 2),
            "pedidos_pendentes": resumo["pendentes"],
            "pedidos_aprovados": resumo["aprovados"],
            "pedidos_cancelados": resumo["cancelados"],
            "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
        }


class SistemaService:
    def __init__(self, produtos, usuarios, pedidos):
        self._produtos = produtos
        self._usuarios = usuarios
        self._pedidos = pedidos

    def contagens(self):
        return {
            "produtos": self._produtos.count(),
            "usuarios": self._usuarios.count(),
            "pedidos": self._pedidos.count(),
        }
