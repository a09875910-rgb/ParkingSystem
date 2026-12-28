
from getpass import getpass

from werkzeug.security import generate_password_hash
from database import get_db_connection


def create_admin():
    conn = get_db_connection()

    try:
        # 確認目前是否已有使用者
        user_count = conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        if user_count > 0:
            print("系統已有使用者，禁止再次建立初始管理員。")
            return

        # 查詢管理員角色
        role = conn.execute(
            "SELECT role_id FROM roles WHERE role_name = ?",
            ("admin",)
        ).fetchone()

        if role is None:
            print("找不到 admin 角色，請先確認 roles 資料表。")
            return

        # 輸入管理員帳號
        username = input("請輸入管理員帳號（至少 4 個字元）：").strip()

        if len(username) < 4:
            print("帳號長度至少需要 4 個字元。")
            return

        # 輸入密碼（不會顯示在畫面上）
        password = getpass("請輸入管理員密碼（至少 8 個字元）：")

        if len(password) < 8:
            print("密碼長度至少需要 8 個字元。")
            return

        confirm_password = getpass("請再次輸入密碼：")

        if password != confirm_password:
            print("兩次輸入的密碼不一致。")
            return

        # 密碼雜湊
        password_hash = generate_password_hash(password)

        # 建立管理員
        conn.execute(
            """
            INSERT INTO users (username, password_hash, role_id, status)
            VALUES (?, ?, ?, 'ACTIVE')
            """,
            (username, password_hash, role["role_id"])
        )

        conn.commit()

        print("\n管理員帳號建立成功！")
        print("帳號：", username)
        print("角色：admin")

    except Exception as e:
        conn.rollback()
        print("建立管理員失敗：", e)

    finally:
        conn.close()


if __name__ == "__main__":
    create_admin()
