
import uuid
from datetime import datetime
from database import get_db_connection
from models.payment_record import get_payment_history
from services.parking_calculator import calculate_parking_fee




# 執行模擬付款，付款成功後自動完成車輛離場
def process_payment(record_id, payment_method):

    conn = get_db_connection()

    try:
        # 開始資料庫交易，避免重複付款
        conn.execute("BEGIN IMMEDIATE")

        # 查詢停車紀錄
        cursor = conn.execute(
            """
            SELECT *
            FROM parking_records
            WHERE record_id = ?
            """,
            (record_id,)
        )

        record = cursor.fetchone()

        if record is None:
            conn.rollback()
            return {
                "success": False,
                "message": "找不到停車紀錄"
            }

        # 檢查是否已經付款
        if record["payment_status"] == "PAID":
            conn.rollback()
            return {
                "success": False,
                "message": "此筆停車紀錄已經付款"
            }

        # 檢查車輛是否仍在停車場
        if record["status"] != "PARKING":
            conn.rollback()
            return {
                "success": False,
                "message": "此車輛已經離場"
            }

        # 檢查付款方式
        if payment_method not in ["信用卡", "現金"]:
            conn.rollback()
            return {
                "success": False,
                "message": "不支援的付款方式"
            }

        # 使用同一個時間作為付款時間與離場時間
        exit_time = datetime.now()
        paid_time = exit_time.strftime("%Y-%m-%d %H:%M:%S")

        # 計算停車費與總停車分鐘數
        fee_result = calculate_parking_fee(
            record,
            current_time=exit_time
        )

        amount = fee_result["amount"]
        parking_minutes = fee_result["parking_minutes"]

        if amount is None or amount <= 0:
            conn.rollback()
            return {
                "success": False,
                "message": "付款金額不正確"
            }

        # 產生模擬交易編號
        transaction_no = "TXN" + uuid.uuid4().hex[:12].upper()

        # 新增成功付款紀錄
        conn.execute(
            """
            INSERT INTO payment_records (
                record_id,
                payment_method,
                paid_amount,
                payment_status,
                transaction_no,
                paid_time,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record_id,
                payment_method,
                amount,
                "SUCCESS",
                transaction_no,
                paid_time,
                paid_time
            )
        )

        # 同時更新付款狀態與車輛離場資料
        cursor = conn.execute(
            """
            UPDATE parking_records
            SET
                payment_status = 'PAID',
                exit_time = ?,
                parking_minutes = ?,
                amount = ?,
                status = 'COMPLETED'
            WHERE record_id = ?
              AND payment_status != 'PAID'
              AND status = 'PARKING'
            """,
            (
                paid_time,
                parking_minutes,
                amount,
                record_id
            )
        )

        # 確認停車紀錄更新成功
        if cursor.rowcount != 1:
            conn.rollback()
            return {
                "success": False,
                "message": "付款失敗，車輛離場紀錄更新異常"
            }

        # 付款與離場一起提交
        conn.commit()

        return {
            "success": True,
            "message": "付款成功，車輛已自動離場",
            "data": {
                "record_id": record_id,
                "payment_method": payment_method,
                "paid_amount": amount,
                "transaction_no": transaction_no,
                "paid_time": paid_time,
                "exit_time": paid_time,
                "parking_minutes": parking_minutes,
                "status": "COMPLETED"
            }
        }

    except Exception as e:

        conn.rollback()

        print("付款發生錯誤：", repr(e))

        return {
            "success": False,
            "message": "付款處理發生錯誤"
        }

    finally:
        conn.close()



# 根據車牌查詢未付款的停車紀錄
def get_unpaid_parking_record(plate_number):

    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            SELECT
                p.record_id,
                v.plate_number,
                p.entry_time,
                p.amount,
                p.payment_status,
                p.status,
                p.hourly_rate_snapshot,
                p.free_minutes_snapshot,
                p.daily_cap_snapshot
            FROM parking_records p
            JOIN vehicles v
                ON p.vehicle_id = v.vehicle_id
            WHERE v.plate_number = ?
            AND p.payment_status = 'UNPAID'
            AND p.status = 'PARKING'
            ORDER BY p.record_id DESC
            LIMIT 1
            """,
            (plate_number,)
        )

        record = cursor.fetchone()

        if record is None:
            return {
                "success": False,
                "message": "找不到此車牌的未付款停車紀錄"
            }

        # 使用 UC2 相同的計算方式
        fee_result = calculate_parking_fee(record)

        return {
            "success": True,
            "message": "查詢成功",
            "data": {
                "record_id": record["record_id"],
                "plate_number": record["plate_number"],
                "entry_time": record["entry_time"],
                "parking_minutes": fee_result["parking_minutes"],
                "hourly_rate": fee_result["hourly_rate"],
                "amount": fee_result["amount"]
            }
        }

    except Exception as e:

        print("查詢未付款紀錄失敗：", e)

        return {
            "success": False,
            "message": "查詢時發生錯誤"
        }

    finally:
        conn.close()


# UC4：查詢車輛的繳費紀錄
def search_payment_history(plate_number):

    # 呼叫 Model 查詢資料庫
    records = get_payment_history(plate_number)

    # 檢查查詢是否發生錯誤
    if records is None:
        return {
            "success": False,
            "message": "查詢繳費紀錄時發生錯誤"
        }

    # 檢查是否有付款紀錄
    if len(records) == 0:
        return {
            "success": False,
            "message": "查無此車牌的繳費紀錄"
        }

    return {
        "success": True,
        "message": "查詢成功",
        "data": records
    }
