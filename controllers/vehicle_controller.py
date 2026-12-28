
from flask import Blueprint, request, jsonify
from controllers.user_controller import driver_required, manager_required
from services.vehicle_service import (
    recognize_vehicle,
    search_vehicles,
    add_vehicle,
    edit_vehicle,
    change_vehicle_status
)

vehicle_bp = Blueprint("vehicle", __name__)


# ==============================
# UC1：車輛進場
# ==============================

@vehicle_bp.route("/api/vehicle/recognize", methods=["POST"])
def vehicle_recognize():
    data = request.get_json() or {}

    plate_number = data.get("plate_number", "")
    vehicle_type = data.get("vehicle_type", "")

    if not plate_number or not vehicle_type:
        return jsonify({
            "success": False,
            "message": "請輸入車牌號碼及車輛類型"
        }), 400

    result = recognize_vehicle(plate_number, vehicle_type)

    return jsonify(result)


# ==============================
# UC7：車輛管理
# ==============================

# 查詢所有車輛
@vehicle_bp.route("/api/vehicles", methods=["GET"])
@manager_required
def vehicle_list():
    result = search_vehicles()

    return jsonify(result)


# 新增車輛
@vehicle_bp.route("/api/vehicles", methods=["POST"])
@manager_required
def vehicle_create():
    data = request.get_json() or {}

    plate_number = data.get("plate_number", "")
    vehicle_type = data.get("vehicle_type", "")
    owner_note = data.get("owner_note", "")

    result = add_vehicle(
        plate_number,
        vehicle_type,
        owner_note
    )

    return jsonify(result), 200 if result["success"] else 400


# 修改車輛資料
@vehicle_bp.route("/api/vehicles/<int:vehicle_id>", methods=["PUT"])
@manager_required
def vehicle_update(vehicle_id):
    data = request.get_json() or {}

    plate_number = data.get("plate_number", "")
    vehicle_type = data.get("vehicle_type", "")
    owner_note = data.get("owner_note", "")

    result = edit_vehicle(
        vehicle_id,
        plate_number,
        vehicle_type,
        owner_note
    )

    return jsonify(result), 200 if result["success"] else 400


# 啟用或停用車輛
@vehicle_bp.route("/api/vehicles/<int:vehicle_id>/status", methods=["PUT"])
@manager_required
def vehicle_status_update(vehicle_id):
    data = request.get_json() or {}

    is_active = data.get("is_active")

    if is_active not in (0, 1):
        return jsonify({
            "success": False,
            "message": "請提供正確的車輛狀態"
        }), 400

    result = change_vehicle_status(vehicle_id, is_active)

    return jsonify(result), 200 if result["success"] else 400
