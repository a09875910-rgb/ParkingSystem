
from database import get_db_connection
from datetime import datetime

# 根據費率編號查詢費率（UC2 使用）
def get_rate_policy(rate_id):

    conn = get_db_connection()

    try:
        rate = conn.execute(
            """
            SELECT *
            FROM rate_policies
            WHERE rate_id = ?
            """,
            (rate_id,)
        ).fetchone()

        return rate

    finally:
        conn.close()


# 查詢所有停車費率（UC6 使用）
def get_all_rate_policies():

    conn = get_db_connection()

    try:
        rates = conn.execute(
            """
            SELECT *
            FROM rate_policies
            ORDER BY rate_id DESC
            """
        ).fetchall()

        return [dict(rate) for rate in rates]

    except Exception as e:
        print("查詢所有停車費率失敗：", e)
        return None

    finally:
        conn.close()


# 新增停車費率（UC6 使用）
def create_rate_policy(hourly_rate, free_minutes, daily_cap,
                       effective_from, effective_to, is_active):

    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            INSERT INTO rate_policies (
                hourly_rate,
                free_minutes,
                daily_cap,
                effective_from,
                effective_to,
                is_active
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                hourly_rate,
                free_minutes,
                daily_cap,
                effective_from,
                effective_to,
                is_active
            )
        )

        conn.commit()
        return cursor.lastrowid

    except Exception as e:
        print("新增停車費率失敗：", e)
        conn.rollback()
        return None

    finally:
        conn.close()


# 修改停車費率（UC6 使用）
def update_rate_policy(rate_id, hourly_rate, free_minutes,
                       daily_cap, effective_from, effective_to):

    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            UPDATE rate_policies
            SET
                hourly_rate = ?,
                free_minutes = ?,
                daily_cap = ?,
                effective_from = ?,
                effective_to = ?
            WHERE rate_id = ?
            """,
            (
                hourly_rate,
                free_minutes,
                daily_cap,
                effective_from,
                effective_to,
                rate_id
            )
        )

        conn.commit()
        return cursor.rowcount > 0

    except Exception as e:
        print("修改停車費率失敗：", e)
        conn.rollback()
        return False

    finally:
        conn.close()


# 啟用指定費率，並停用其他費率（UC6 使用）
def activate_rate_policy(rate_id):

    conn = get_db_connection()

    try:
        today = datetime.now().strftime("%Y-%m-%d")

        # 查詢指定費率
        rate = conn.execute(
            """
            SELECT * FROM rate_policies
            WHERE rate_id = ?
            """,
            (rate_id,)
        ).fetchone()

        if rate is None:
            return False

        # 檢查生效日期
        if rate["effective_from"] > today:
            print("此費率尚未到生效日期")
            return False

        # 檢查失效日期
        if rate["effective_to"] is not None:
            if rate["effective_to"] < today:
                print("此費率已經失效")
                return False

        # 停用其他費率
        conn.execute(
            """
            UPDATE rate_policies
            SET is_active = 0
            """
        )

        # 啟用指定費率
        conn.execute(
            """
            UPDATE rate_policies
            SET is_active = 1
            WHERE rate_id = ?
            """,
            (rate_id,)
        )

        conn.commit()
        return True

    except Exception as e:
        print("啟用停車費率失敗：", e)
        conn.rollback()
        return False

    finally:
        conn.close()