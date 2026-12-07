from flask import Blueprint

from ..controllers import pedido_controller as c
from ..middlewares.auth import require_admin

bp = Blueprint("pedidos", __name__)

bp.add_url_rule("/pedidos", "criar_pedido", c.criar_pedido, methods=["POST"])
bp.add_url_rule("/pedidos", "listar_todos_pedidos", require_admin(c.listar_todos_pedidos), methods=["GET"])
bp.add_url_rule("/pedidos/usuario/<int:usuario_id>", "listar_pedidos_usuario", c.listar_pedidos_usuario, methods=["GET"])
bp.add_url_rule("/pedidos/<int:pedido_id>/status", "atualizar_status_pedido",
                require_admin(c.atualizar_status_pedido), methods=["PUT"])
