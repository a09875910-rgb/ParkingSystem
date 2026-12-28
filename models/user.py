
from database import get_db_connection
from datetime import datetime


# 查詢所有使用者
def get_all_users():
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                user_id,
                username,
                role_id,
                status,
                created_at
            FROM users
            ORDER BY user_id DESC
        """)

        users = cursor.fetchall()

        return [dict(user) for user in users]

    finally:
        conn.close()


# 根據使用者 ID 查詢
def get_user_by_id(user_id):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM users
            WHERE user_id = ?
        """, (user_id,))

        user = cursor.fetchone()

        return dict(user) if user else None

    finally:
        conn.close()


# 根據帳號查詢
def get_user_by_username(username):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM users
            WHERE username = ?
        """, (username,))

        user = cursor.fetchone()

        return dict(user) if user else None

    finally:
        conn.close()


# 新增使用者
def create_user(username, password_hash, role_id):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("""
            INSERT INTO users (
                username,
                password_hash,
                role_id,
                status,
                created_at
            )
            VALUES (?, ?, ?, 'ACTIVE', ?)
        """, (
            username,
            password_hash,
            role_id,
            created_at
        ))

        conn.commit()

        return cursor.lastrowid

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# 修改使用者角色
def update_user_role(user_id, role_id):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE users
            SET role_id = ?
            WHERE user_id = ?
        """, (role_id, user_id))

        conn.commit()

        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# 啟用或停用帳號
def set_user_status(user_id, status):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE users
            SET status = ?
            WHERE user_id = ?
        """, (status, user_id))

        conn.commit()

        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# 修改使用者密碼
def update_user_password(user_id, password_hash):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE users
            SET password_hash = ?
            WHERE user_id = ?
        """, (password_hash, user_id))

        conn.commit()

        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# 查詢所有角色
def get_all_roles():
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT role_id, role_name, permissions
            FROM roles
            ORDER BY role_id
        """)

        roles = cursor.fetchall()

        return [dict(role) for role in roles]

    finally:
        conn.close()


# 根據角色 ID 查詢角色
def get_role_by_id(role_id):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT role_id, role_name, permissions
            FROM roles
            WHERE role_id = ?
        """, (role_id,))

        role = cursor.fetchone()

        return dict(role) if role else None

    finally:
        conn.close()

# 查詢目前啟用中的管理員人數
def count_active_admins():
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM users
            WHERE role_id = 3
            AND status = 'ACTIVE'
        """)

        result = cursor.fetchone()

        return result["total"]

    finally:
        conn.close()

# 永久刪除使用者
def delete_user(user_id):
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM users
            WHERE user_id = ?
        """, (user_id,))

        conn.commit()

        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()