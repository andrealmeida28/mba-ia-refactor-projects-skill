from flask import Blueprint

from controllers import report_controller as controller
from middlewares.auth import auth_required

report_bp = Blueprint('reports', __name__)


@report_bp.get('/reports/summary')
@auth_required
def summary_report():
    return controller.summary_report()


@report_bp.get('/reports/user/<int:user_id>')
@auth_required
def user_report(user_id):
    return controller.user_report(user_id)
