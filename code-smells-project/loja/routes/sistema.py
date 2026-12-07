from flask import Blueprint

from ..controllers import relatorio_controller, sistema_controller
from ..middlewares.auth import require_admin

bp = Blueprint("sistema", __name__)

bp.add_url_rule("/", "index", sistema_controller.index, methods=["GET"])
bp.add_url_rule("/health", "health_check", sistema_controller.health_check, methods=["GET"])
bp.add_url_rule("/relatorios/vendas", "relatorio_vendas", require_admin(relatorio_controller.relatorio_vendas),
                methods=["GET"])
