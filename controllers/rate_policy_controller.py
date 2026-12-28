
from flask import Blueprint, jsonify, request

from services.rate_policy_service import (
    search_all_rate_policies,
    add_rate_policy,
    edit_rate_policy,
    enable_rate_policy
)


rate_policy_bp = Blueprint("rate_policy", __name__)


# UC6：查詢所有停車費率
@rate_policy_bp.route("/api/rate-policies", methods=["GET"])
def get_rate_policies():

    result = search_all_rate_policies()

    if result["success"]:
        return jsonify(result), 200

    return jsonify(result), 500


# UC6：新增停車費率
@rate_policy_bp.route("/api/rate-policies", methods=["POST"])
def add_rate():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "請提供費率資料"
        }), 400

    result = add_rate_policy(data)

    if result["success"]:
        return jsonify(result), 201

    return jsonify(result), 400


# UC6：修改停車費率
@rate_policy_bp.route(
    "/api/rate-policies/<int:rate_id>",
    methods=["PUT"]
)
def update_rate(rate_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "請提供費率資料"
        }), 400

    result = edit_rate_policy(rate_id, data)

    if result["success"]:
        return jsonify(result), 200

    return jsonify(result), 400


# UC6：啟用停車費率
@rate_policy_bp.route(
    "/api/rate-policies/<int:rate_id>/activate",
    methods=["POST"]
)
def activate_rate(rate_id):

    result = enable_rate_policy(rate_id)

    if result["success"]:
        return jsonify(result), 200

    return jsonify(result), 400
