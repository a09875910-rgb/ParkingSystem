from flask import Blueprint, jsonify, request
from services.parking_record_service import (
    search_all_parking_records,
    process_vehicle_exit
)

# 建立 Blueprint
parking_record_bp = Blueprint("parking_record", __name__)


# UC5：查詢所有車輛進出紀錄 API
@parking_record_bp.route("/api/parking/records", methods=["GET"])
def get_parking_records():

    result = search_all_parking_records()

    if result["success"]:
        return jsonify(result), 200

    return jsonify(result), 500


# UC5：車輛出場 API
@parking_record_bp.route("/api/parking/exit", methods=["POST"])
def vehicle_exit():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "請提供停車紀錄編號"
        }), 400

    record_id = data.get("record_id")

    if isinstance(record_id, bool) or not isinstance(record_id, int) or record_id <= 0:
        return jsonify({
            "success": False,
            "message": "停車紀錄編號必須是正整數"
        }), 400

    result = process_vehicle_exit(record_id)

    if result["success"]:
        return jsonify(result), 200

    return jsonify(result), 400
