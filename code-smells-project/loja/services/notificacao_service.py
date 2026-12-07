"""Notificações de pedidos. Hoje apenas registra em log (mesmo efeito da versão anterior),
mas concentra o ponto onde uma integração real de e-mail/SMS/push seria plugada."""
import logging

from ..models.constants import StatusPedido

log = logging.getLogger(__name__)


class NotificacaoService:
    def pedido_criado(self, pedido_id, usuario_id):
        log.info("EMAIL: pedido %s criado para usuario %s", pedido_id, usuario_id)
        log.info("SMS: seu pedido foi recebido (pedido %s)", pedido_id)
        log.info("PUSH: novo pedido %s recebido pelo sistema", pedido_id)

    def status_alterado(self, pedido_id, status):
        if status == StatusPedido.APROVADO:
            log.info("NOTIFICAÇÃO: pedido %s foi aprovado! Preparar envio.", pedido_id)
        elif status == StatusPedido.CANCELADO:
            log.info("NOTIFICAÇÃO: pedido %s cancelado. Devolver estoque.", pedido_id)
