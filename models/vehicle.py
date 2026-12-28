
from database import get_db_connection
from datetime import datetime

# 查詢所有車輛
def get_all_vehicles():
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                vehicle_id,
                plate_number,
                vehicle_type,
                owner_note,
                is_active,
                created_at
            FROM vehicles
            ORDER BY vehicle_id DESC
        """)

        vehicles = cursor.fetchall()

        return [dict(vehicle) for vehicle in vehicles]

    finally:
        conn.close()


# 根據車輛 ID 查詢車輛
def get_vehicle_by_id(vehicle_id):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM vehicles
            WHERE vehicle_id = ?
        """, (vehicle_id,))

        vehicle = cursor.fetchone()

        return dict(vehicle) if vehicle else None

    finally:
        conn.close()


# 根據車牌查詢車輛
def get_vehicle_by_plate(plate_number):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM vehicles
            WHERE plate_number = ?
        """, (plate_number,))

        vehicle = cursor.fetchone()

        return dict(vehicle) if vehicle else None

    finally:
        conn.close()


# 新增車輛
# 新增車輛
def create_vehicle(plate_number, vehicle_type, owner_note=""):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        # 取得台灣本地時間
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("""
            INSERT INTO vehicles (
                plate_number,
                vehicle_type,
                owner_note,
                is_active,
                created_at
            )
            VALUES (?, ?, ?, 1, ?)
        """, (
            plate_number,
            vehicle_type,
            owner_note,
            created_at
        ))

        conn.commit()

        return cursor.lastrowid

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# 修改車輛資料
def update_vehicle(vehicle_id, plate_number, vehicle_type, owner_note):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE vehicles
            SET
                plate_number = ?,
                vehicle_type = ?,
                owner_note = ?
            WHERE vehicle_id = ?
        """, (
            plate_number,
            vehicle_type,
            owner_note,
            vehicle_id
        ))

        conn.commit()

        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# 啟用或停用車輛
def set_vehicle_active(vehicle_id, is_active):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE vehicles
            SET is_active = ?
            WHERE vehicle_id = ?
        """, (is_active, vehicle_id))

        conn.commit()

        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
