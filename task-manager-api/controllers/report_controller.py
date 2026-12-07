from flask import jsonify

from controllers import services


def summary_report():
    return jsonify(services().reports.summary()), 200


def user_report(user_id):
    return jsonify(services().reports.user_report(user_id)), 200
