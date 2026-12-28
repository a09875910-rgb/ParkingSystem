
from database import get_db_connection


# 根據車牌查詢目前停車紀錄
def get_current_parking_record(plate_number):

    conn = get_db_connection()

    try:
        record = conn.execute(
            """
            SELECT
                parking_records.*,
                vehicles.plate_number,
                vehicles.vehicle_type
            FROM parking_records
            JOIN vehicles
                ON parking_records.vehicle_id = vehicles.vehicle_id
            WHERE vehicles.plate_number = ?
              AND parking_records.status = 'PARKING'
            ORDER BY parking_records.entry_time DESC
            LIMIT 1
            """,
            (plate_number.upper().strip(),)
        ).fetchone()

        return record

    finally:
        conn.close()

# UC5：查詢所有車輛進出紀錄
def get_all_parking_records():
    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            SELECT
                p.record_id,
                v.plate_number,
                v.vehicle_type,
                p.entry_time,
                p.exit_time,
                p.parking_minutes,
                p.amount,
                p.payment_status,
                p.status
            FROM parking_records p
            JOIN vehicles v
                ON p.vehicle_id = v.vehicle_id
            ORDER BY p.entry_time DESC
            """
        )

        records = cursor.fetchall()

        return [dict(row) for row in records]

    except Exception as e:
        print("查詢車輛進出紀錄失敗：", e)
        return None

    finally:
        conn.close()


# UC5：更新車輛出場紀錄
def update_parking_exit(record_id, exit_time, parking_minutes, amount):
    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            UPDATE parking_records
            SET
                exit_time = ?,
                parking_minutes = ?,
                amount = ?,
                status = 'COMPLETED'
            WHERE record_id = ?
              AND status = 'PARKING'
            """,
            (exit_time, parking_minutes, amount, record_id)
        )

        print("出場更新 record_id：", record_id)
        print("SQL 更新筆數：", cursor.rowcount)

        conn.commit()

        return cursor.rowcount > 0

    except Exception as e:
        print("更新車輛出場紀錄失敗：", repr(e))
        conn.rollback()
        return False

    finally:
        conn.close()

# UC5：根據停車紀錄編號查詢停車資料
def get_parking_record_by_id(record_id):
    conn = get_db_connection()

    try:
        cursor = conn.execute(
        """
        SELECT
            p.*,
            v.plate_number,
            v.vehicle_type
        FROM parking_records p
        JOIN vehicles v
            ON p.vehicle_id = v.vehicle_id
        WHERE p.record_id = ?
        AND p.status = 'PARKING'
        """,
        (record_id,)
    )

        record = cursor.fetchone()

        if record is None:
            return None

        return dict(record)

    except Exception as e:
        print("查詢停車紀錄失敗：", e)
        return None

    finally:
        conn.close()
