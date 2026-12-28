
import os
from werkzeug.security import generate_password_hash
from database import get_db_connection


def bootstrap_admin():
    username = os.environ.get("INITIAL_ADMIN_USERNAME", "").strip()
    password = os.environ.get("INITIAL_ADMIN_PASSWORD", "")

    # 尚未設定環境變數時，不建立帳號
    if not username or not password:
        print("未設定初始管理員環境變數，跳過建立。")
        return

    if len(username) < 4 or len(password) < 8:
        print("初始管理員帳號或密碼長度不符合要求。")
        return

    conn = get_db_connection()

    try:
        role = conn.execute(
            "SELECT role_id FROM roles WHERE role_name = ?",
            ("admin",)
        ).fetchone()

        if role is None:
            print("找不到 admin 角色。")
            return

        existing_admin = conn.execute(
            "SELECT user_id FROM users WHERE role_id = ? LIMIT 1",
            (role["role_id"],)
        ).fetchone()

        if existing_admin:
            print("系統管理員已存在，跳過建立。")
            return

        existing_user = conn.execute(
            "SELECT user_id FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if existing_user:
            print("初始管理員帳號已被其他角色使用，無法建立。")
            return

        password_hash = generate_password_hash(password)

        conn.execute(
            """
            INSERT INTO users
            (username, password_hash, role_id, status)
            VALUES (?, ?, ?, 'ACTIVE')
            """,
            (username, password_hash, role["role_id"])
        )

        conn.commit()
        print("初始系統管理員建立成功！")

    except Exception as e:
        conn.rollback()
        print("初始系統管理員建立失敗：", e)

    finally:
        conn.close()
