from database import get_db_connection
from datetime import datetime


# 檢查車牌格式
def check_plate_format(plate_number):

    plate_number = plate_number.strip().upper()

    if len(plate_number) < 5 or len(plate_number) > 8:
        return False

    return True


# 車牌辨識
def recognize_vehicle(plate_number, vehicle_type):

    plate_number = plate_number.strip().upper()

    # 檢查車牌格式
    if not check_plate_format(plate_number):
        return {
            "success": False,
            "message": "車牌格式錯誤"
        }

    conn = get_db_connection()

    try:

        # 查詢車輛是否存在
        vehicle = conn.execute(
            """
            SELECT * FROM vehicles
            WHERE plate_number = ?
            """,
            (plate_number,)
        ).fetchone()

        # 如果車輛不存在，就新增
        if vehicle is None:

            conn.execute(
                """
                INSERT INTO vehicles
                (plate_number, vehicle_type, owner_note, is_active, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    plate_number,
                    vehicle_type,
                    "",
                    1,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                )
            )

            conn.commit()

            vehicle = conn.execute(
                """
                SELECT * FROM vehicles
                WHERE plate_number = ?
                """,
                (plate_number,)
            ).fetchone()

        # 檢查車輛是否啟用
        if vehicle["is_active"] == 0:
            return {
                "success": False,
                "message": "此車輛目前已停用"
            }

        # 檢查是否已有尚未離場的停車紀錄
        parking = conn.execute(
            """
            SELECT * FROM parking_records
            WHERE vehicle_id = ? AND status = 'PARKING'
            """,
            (vehicle["vehicle_id"],)
        ).fetchone()

        if parking is not None:
            return {
                "success": False,
                "message": "此車輛目前已在停車場內"
            }

        # 建立進場紀錄
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        rate = conn.execute(
            """
            SELECT * FROM rate_policies
            WHERE is_active = 1
            AND effective_from <= ?
            AND (effective_to IS NULL OR effective_to >= ?)
            ORDER BY effective_from DESC, rate_id DESC
            LIMIT 1
            """,
            (
                datetime.now().strftime("%Y-%m-%d"),
                datetime.now().strftime("%Y-%m-%d")
            )
        ).fetchone()

        if rate is None:
            return {
                "success": False,
                "message": "目前沒有可用的停車費率"
            }

        conn.execute(
            """
            INSERT INTO parking_records
            (
                vehicle_id,
                rate_id,
                entry_time,
                payment_status,
                status,
                hourly_rate_snapshot,
                free_minutes_snapshot,
                daily_cap_snapshot
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vehicle["vehicle_id"],
                rate["rate_id"],
                now,
                "UNPAID",
                "PARKING",
                rate["hourly_rate"],
                rate["free_minutes"],
                rate["daily_cap"]
            )
        )

        conn.commit()

        return {
            "success": True,
            "message": "車牌辨識成功，車輛已完成進場",
            "plate_number": plate_number,
            "vehicle_type": vehicle_type,
            "entry_time": now
        }

    except Exception as e:

        conn.rollback()

        return {
            "success": False,
            "message": f"系統發生錯誤：{str(e)}"
        }

    finally:
        conn.close()


# ==============================
# UC7：車輛管理
# ==============================

from models.vehicle import (
    get_all_vehicles,
    get_vehicle_by_id,
    get_vehicle_by_plate,
    create_vehicle,
    update_vehicle,
    set_vehicle_active
)


# 查詢所有車輛
def search_vehicles():
    try:
        vehicles = get_all_vehicles()

        return {
            "success": True,
            "data": vehicles
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"查詢車輛失敗：{str(e)}"
        }


# 新增車輛
def add_vehicle(plate_number, vehicle_type, owner_note=""):
    plate_number = plate_number.strip().upper()
    vehicle_type = vehicle_type.strip()
    owner_note = owner_note.strip()

    if not check_plate_format(plate_number):
        return {
            "success": False,
            "message": "車牌格式錯誤"
        }

    if not vehicle_type:
        return {
            "success": False,
            "message": "請選擇車輛類型"
        }

    try:
        if get_vehicle_by_plate(plate_number):
            return {
                "success": False,
                "message": "此車牌已經存在"
            }

        vehicle_id = create_vehicle(
            plate_number,
            vehicle_type,
            owner_note
        )

        return {
            "success": True,
            "message": "新增車輛成功",
            "vehicle_id": vehicle_id
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"新增車輛失敗：{str(e)}"
        }


# 修改車輛資料
def edit_vehicle(vehicle_id, plate_number, vehicle_type, owner_note=""):
    plate_number = plate_number.strip().upper()
    vehicle_type = vehicle_type.strip()
    owner_note = owner_note.strip()

    if not check_plate_format(plate_number):
        return {
            "success": False,
            "message": "車牌格式錯誤"
        }

    if not vehicle_type:
        return {
            "success": False,
            "message": "請選擇車輛類型"
        }

    try:
        vehicle = get_vehicle_by_id(vehicle_id)

        if vehicle is None:
            return {
                "success": False,
                "message": "找不到此車輛"
            }

        existing = get_vehicle_by_plate(plate_number)

        if existing and existing["vehicle_id"] != vehicle_id:
            return {
                "success": False,
                "message": "此車牌已經被其他車輛使用"
            }

        update_vehicle(
            vehicle_id,
            plate_number,
            vehicle_type,
            owner_note
        )

        return {
            "success": True,
            "message": "修改車輛資料成功"
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"修改車輛資料失敗：{str(e)}"
        }


# 啟用或停用車輛
def change_vehicle_status(vehicle_id, is_active):
    try:
        vehicle = get_vehicle_by_id(vehicle_id)

        if vehicle is None:
            return {
                "success": False,
                "message": "找不到此車輛"
            }

        if is_active not in (0, 1):
            return {
                "success": False,
                "message": "車輛狀態設定錯誤"
            }

        if is_active == 0:
            conn = get_db_connection()

            try:
                parking = conn.execute("""
                    SELECT record_id
                    FROM parking_records
                    WHERE vehicle_id = ?
                    AND status = 'PARKING'
                    LIMIT 1
                """, (vehicle_id,)).fetchone()

            finally:
                conn.close()

            if parking:
                return {
                    "success": False,
                    "message": "此車輛目前仍在停車場內，無法停用"
                }

        set_vehicle_active(vehicle_id, is_active)

        return {
            "success": True,
            "message": "車輛已啟用" if is_active == 1 else "車輛已停用"
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"修改車輛狀態失敗：{str(e)}"
        }
