
import sqlite3
from database import get_db_connection
from datetime import datetime


# 新增付款紀錄
def create_payment_record(
    record_id,
    payment_method,
    paid_amount,
    payment_status,
    transaction_no
):
    conn = get_db_connection()

    try:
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
                paid_amount,
                payment_status,
                transaction_no,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
        )

        conn.commit()
        return True

    except Exception as e:
        conn.rollback()
        print("新增付款紀錄失敗：", e)
        return False

    finally:
        conn.close()


# 查詢指定停車紀錄的付款紀錄
def get_payment_record(record_id):
    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            SELECT *
            FROM payment_records
            WHERE record_id = ?
            ORDER BY payment_id DESC
            """,
            (record_id,)
        )

        return cursor.fetchone()

    finally:
        conn.close()


# 根據車牌查詢所有付款紀錄
def get_payment_history(plate_number):

    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            SELECT
                pr.payment_id,
                pr.record_id,
                v.plate_number,
                pr.payment_method,
                pr.paid_amount,
                pr.payment_status,
                pr.transaction_no,
                pr.paid_time
            FROM payment_records pr
            JOIN parking_records p
                ON pr.record_id = p.record_id
            JOIN vehicles v
                ON p.vehicle_id = v.vehicle_id
            WHERE v.plate_number = ?
            ORDER BY pr.paid_time DESC
            """,
            (plate_number,)
        )

        records = cursor.fetchall()

        return [dict(row) for row in records]

    except Exception as e:

        print("查詢繳費紀錄失敗：", e)
        return None

    finally:
        conn.close()

def get_successful_payment_by_record_id(record_id):
    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            SELECT paid_amount
            FROM payment_records
            WHERE record_id = ?
              AND payment_status = 'SUCCESS'
            ORDER BY payment_id DESC
            LIMIT 1
            """,
            (record_id,)
        )

        payment = cursor.fetchone()

        if payment is None:
            return None

        return dict(payment)

    except Exception as e:
        print("查詢付款紀錄失敗：", e)
        return None

    finally:
        conn.close()