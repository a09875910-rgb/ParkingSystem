
from flask import Blueprint, request, jsonify

from models.parking_record import get_current_parking_record
from services.parking_calculator import calculate_parking_fee


parking_fee_bp = Blueprint("parking_fee", __name__)


# UC2：查詢停車費
@parking_fee_bp.route("/api/parking/fee", methods=["POST"])
def query_parking_fee():

    data = request.get_json(silent=True) or {}

    plate_number = data.get("plate_number", "").strip().upper()

    if not plate_number:
        return jsonify({
            "success": False,
            "message": "請輸入車牌號碼"
        }), 400

    # 查詢目前停車紀錄
    record = get_current_parking_record(plate_number)

    if record is None:
        return jsonify({
            "success": False,
            "message": "查無此車輛的停車紀錄，或車輛已經離場"
        }), 404

    # 計算停車費
    result = calculate_parking_fee(record)

    result["plate_number"] = record["plate_number"]
    result["vehicle_type"] = record["vehicle_type"]

    return jsonify({
        "success": True,
        "message": "查詢成功",
        "data": result
    })
