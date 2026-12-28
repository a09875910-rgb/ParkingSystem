
from flask import Blueprint, request, jsonify
from services.payment_service import (
    process_payment,
    get_unpaid_parking_record,
    search_payment_history
)


# 建立 Blueprint
payment_bp = Blueprint("payment", __name__)


# UC3：線上繳費 API
@payment_bp.route("/api/payment/pay", methods=["POST"])
def pay():

    data = request.get_json()

    # 檢查是否有傳入資料
    if not data:
        return jsonify({
            "success": False,
            "message": "請提供付款資料"
        }), 400

    record_id = data.get("record_id")
    payment_method = data.get("payment_method")

    # 檢查停車紀錄編號
    if record_id is None:
        return jsonify({
            "success": False,
            "message": "缺少停車紀錄編號"
        }), 400

    try:
        record_id = int(record_id)

        if record_id <= 0:
            raise ValueError

    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "停車紀錄編號不正確"
        }), 400

    # 檢查付款方式
    if payment_method not in ["信用卡", "現金"]:
        return jsonify({
            "success": False,
            "message": "請選擇正確的付款方式"
        }), 400

    # 執行付款
    result = process_payment(
        record_id,
        payment_method
    )

    if result["success"]:
        return jsonify(result), 200

    return jsonify(result), 400


# UC3：依車牌查詢未付款紀錄
@payment_bp.route("/api/payment/search", methods=["POST"])
def search_payment():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "請輸入車牌號碼"
        }), 400

    plate_number = data.get("plate_number", "").strip().upper()

    if not plate_number:
        return jsonify({
            "success": False,
            "message": "車牌號碼不可空白"
        }), 400

    result = get_unpaid_parking_record(plate_number)

    if result["success"]:
        return jsonify(result), 200

    return jsonify(result), 404

# UC4：查詢繳費紀錄 API
@payment_bp.route("/api/payment/history", methods=["POST"])
def payment_history():
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "請輸入車牌號碼"
        }), 400

    plate_number = data.get("plate_number")

    if not isinstance(plate_number, str) or not plate_number.strip():
        return jsonify({
            "success": False,
            "message": "車牌號碼不可空白"
        }), 400

    plate_number = plate_number.strip().upper()

    result = search_payment_history(plate_number)

    if result["success"]:
        return jsonify(result), 200

    return jsonify(result), 404