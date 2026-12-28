
from werkzeug.security import generate_password_hash, check_password_hash

from models.user import (
    get_all_users,
    get_user_by_id,
    get_user_by_username,
    delete_user,
    create_user,
    update_user_role,
    set_user_status,
    update_user_password,
    get_all_roles,
    get_role_by_id,
    count_active_admins
)


# 查詢所有使用者
def search_users():
    try:
        users = get_all_users()

        return {
            "success": True,
            "data": users
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }


# 新增使用者
def add_user(username, password, role_id):
    try:
        username = username.strip()

        if not username:
            return {"success": False, "message": "帳號不可為空"}

        if len(username) < 4:
            return {"success": False, "message": "帳號至少需要 4 個字元"}

        if not password or len(password) < 8:
            return {"success": False, "message": "密碼至少需要 8 個字元"}

        if get_user_by_username(username):
            return {"success": False, "message": "此帳號已經存在"}

        role = get_role_by_id(role_id)

        if not role:
            return {"success": False, "message": "指定的角色不存在"}

        password_hash = generate_password_hash(password)

        user_id = create_user(username, password_hash, role_id)

        return {
            "success": True,
            "message": "使用者新增成功",
            "user_id": user_id
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }


# 驗證登入
def authenticate_user(username, password):
    try:
        username = username.strip()

        user = get_user_by_username(username)

        if not user:
            return {
                "success": False,
                "message": "帳號或密碼錯誤"
            }

        if user["status"] != "ACTIVE":
            return {
                "success": False,
                "message": "此帳號目前已停用"
            }

        if not check_password_hash(user["password_hash"], password):
            return {
                "success": False,
                "message": "帳號或密碼錯誤"
            }

        role = get_role_by_id(user["role_id"])

        if not role:
            return {
                "success": False,
                "message": "帳號角色設定異常"
            }

        return {
            "success": True,
            "message": "登入成功",
            "user": {
                "user_id": user["user_id"],
                "username": user["username"],
                "role_id": user["role_id"],
                "role_name": role["role_name"]
            }
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }


# 修改使用者角色
def change_user_role(user_id, role_id):
    try:
        user = get_user_by_id(user_id)

        if not user:
            return {"success": False, "message": "找不到此使用者"}

        role = get_role_by_id(role_id)

        if not role:
            return {"success": False, "message": "指定的角色不存在"}

        # 防止最後一位有效管理員被降級
        if (
            user["role_id"] == 3
            and user["status"] == "ACTIVE"
            and role_id != 3
            and count_active_admins() <= 1
        ):
            return {
                "success": False,
                "message": "系統至少需要保留一位啟用中的管理員"
            }

        success = update_user_role(user_id, role_id)

        if not success:
            return {"success": False, "message": "角色修改失敗"}

        return {
            "success": True,
            "message": "使用者角色修改成功"
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }


# 啟用或停用帳號

def change_user_status(user_id, status):
    try:
        if status not in ("ACTIVE", "DISABLED"):
            return {"success": False, "message": "無效的使用者狀態"}

        user = get_user_by_id(user_id)

        if not user:
            return {"success": False, "message": "找不到使用者"}

        # 防止停用最後一位有效管理員
        if (
            user["role_id"] == 3
            and user["status"] == "ACTIVE"
            and status == "DISABLED"
            and count_active_admins() <= 1
        ):
            return {
                "success": False,
                "message": "系統至少需要保留一位啟用中的管理員"
            }

        success = set_user_status(user_id, status)

        if not success:
            return {"success": False, "message": "使用者狀態修改失敗"}

        return {"success": True, "message": "使用者狀態修改成功"}

    except Exception as e:
        return {"success": False, "message": str(e)}



# 修改使用者密碼
def change_user_password(user_id, new_password):
    try:
        user = get_user_by_id(user_id)

        if not user:
            return {"success": False, "message": "找不到此使用者"}

        if not new_password or len(new_password) < 8:
            return {
                "success": False,
                "message": "新密碼至少需要 8 個字元"
            }

        password_hash = generate_password_hash(new_password)

        success = update_user_password(user_id, password_hash)

        if not success:
            return {"success": False, "message": "密碼修改失敗"}

        return {
            "success": True,
            "message": "密碼修改成功"
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }


# 查詢所有角色
def search_roles():
    try:
        return {
            "success": True,
            "data": get_all_roles()
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }

# 永久刪除使用者
def remove_user(user_id, current_user_id):
    try:
        # 確認使用者是否存在
        user = get_user_by_id(user_id)

        if not user:
            return {
                "success": False,
                "message": "找不到此使用者"
            }

        # 不允許刪除自己的帳號
        if int(user_id) == int(current_user_id):
            return {
                "success": False,
                "message": "不能刪除目前登入的管理員帳號"
            }

        # 不允許刪除最後一位有效系統管理員
        if (
            user["role_id"] == 3
            and user["status"] == "ACTIVE"
            and count_active_admins() <= 1
        ):
            return {
                "success": False,
                "message": "系統至少需要保留一位啟用中的管理員"
            }

        # 執行永久刪除
        success = delete_user(user_id)

        if not success:
            return {
                "success": False,
                "message": "使用者刪除失敗"
            }

        return {
            "success": True,
            "message": "使用者已永久刪除"
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }
