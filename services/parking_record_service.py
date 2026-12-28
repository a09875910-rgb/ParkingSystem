# UC5：車輛進出紀錄 Service
import math

from models.parking_record import get_all_parking_records
from datetime import datetime
from models.parking_record import (
    get_parking_record_by_id,
    update_parking_exit
)
from services.parking_calculator import calculate_parking_fee
from models.payment_record import get_successful_payment_by_record_id

# 查詢所有車輛進出紀錄
def search_all_parking_records():

    # 呼叫 Model 查詢資料庫
    records = get_all_parking_records()

    # 檢查資料庫是否發生錯誤
    if records is None:
        return {
            "success": False,
            "message": "查詢車輛進出紀錄時發生錯誤"
        }

    # 即使沒有資料，也視為查詢成功
    return {
        "success": True,
        "message": "查詢成功",
        "data": records
    }


# UC5：車輛出場 Service
def process_vehicle_exit(record_id):
    record = get_parking_record_by_id(record_id)

    if record is None:
        return {
            "success": False,
            "message": "找不到停車紀錄，或車輛已經離場"
        }

    if record["payment_status"] != "PAID":
        return {
            "success": False,
            "message": "此車輛尚未完成付款，無法出場"
        }

    # 查詢實際成功付款的金額
    payment = get_successful_payment_by_record_id(record_id)

    if payment is None:
        return {
            "success": False,
            "message": "找不到成功的付款紀錄，無法出場"
        }

    # 記錄出場時間
    exit_time = datetime.now()
    exit_time_text = exit_time.strftime("%Y-%m-%d %H:%M:%S")

    # 計算總停車時間
    entry_time = datetime.strptime(
        record["entry_time"],
        "%Y-%m-%d %H:%M:%S"
    )

    parking_minutes = max(
        0,
        math.ceil((exit_time - entry_time).total_seconds() / 60)
    )

    # 使用實際付款金額
    amount = payment["paid_amount"]

    success = update_parking_exit(
        record_id,
        exit_time_text,
        parking_minutes,
        amount
    )

    if not success:
        return {
            "success": False,
            "message": "更新出場紀錄失敗"
        }

    return {
        "success": True,
        "message": "車輛出場成功",
        "data": {
            "record_id": record_id,
            "plate_number": record["plate_number"],
            "entry_time": record["entry_time"],
            "exit_time": exit_time_text,
            "parking_minutes": parking_minutes,
            "amount": amount
        }
    }