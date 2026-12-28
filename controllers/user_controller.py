
from flask import Blueprint, request, jsonify, session
from functools import wraps
from models.user import get_user_by_id, get_role_by_id

from services.user_service import (
    search_users,
    add_user,
    authenticate_user,
    change_user_role,
    change_user_status,
    change_user_password,
    remove_user,
    search_roles
)

user_bp = Blueprint("user", __name__)


# 檢查登入狀態、帳號狀態與角色
def verify_session():
    if "user_id" not in session:
        return False

    user = get_user_by_id(session["user_id"])

    if not user or user["status"] != "ACTIVE":
        session.clear()
        return False

    role = get_role_by_id(user["role_id"])

    if not role:
        session.clear()
        return False

    if (
        session.get("role_id") != user["role_id"]
        or session.get("role_name") != role["role_name"]
    ):
        session.clear()
        return False

    return True


# 檢查是否已登入
def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not verify_session():
            return jsonify({
                "success": False,
                "message": "請先登入或帳號已失效"
            }), 401

        return func(*args, **kwargs)

    return wrapper


# 檢查是否為管理員
def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not verify_session():
            return jsonify({
                "success": False,
                "message": "請先登入或帳號已失效"
            }), 401

        if session.get("role_name") != "admin":
            return jsonify({
                "success": False,
                "message": "權限不足，只有管理員可以操作"
            }), 403

        return func(*args, **kwargs)

    return wrapper

# 檢查是否為停車場管理員
def manager_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not verify_session():
            return jsonify({
                "success": False,
                "message": "請先登入或帳號已失效"
            }), 401

        if session.get("role_name") != "manager":
            return jsonify({
                "success": False,
                "message": "權限不足，只有停車場管理員可以操作"
            }), 403

        return func(*args, **kwargs)

    return wrapper

# 檢查是否為駕駛人
def driver_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not verify_session():
            return jsonify({
                "success": False,
                "message": "請先登入或帳號已失效"
            }), 401

        if session.get("role_name") != "driver":
            return jsonify({
                "success": False,
                "message": "權限不足，只有駕駛人可以操作"
            }), 403

        return func(*args, **kwargs)

    return wrapper



# 使用者登入
@user_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    username = data.get("username", "")
    password = data.get("password", "")
    login_role = data.get("login_role", "")

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "請輸入帳號及密碼"
        }), 400

    # 確認登入入口是否合法
    if login_role not in ["manager", "admin"]:
        return jsonify({
            "success": False,
            "message": "無效的登入入口"
        }), 400

    # 驗證帳號密碼
    result = authenticate_user(username, password)

    if not result["success"]:
        return jsonify(result), 401

    user = result["user"]

    # 確認帳號角色是否符合登入入口
    if user["role_name"] != login_role:
        return jsonify({
            "success": False,
            "message": "帳號角色與登入入口不符，請選擇正確的登入入口"
        }), 403

    # 清除舊 Session，避免沿用原本登入狀態
    session.clear()

    session["user_id"] = user["user_id"]
    session["username"] = user["username"]
    session["role_id"] = user["role_id"]
    session["role_name"] = user["role_name"]

    return jsonify({
        "success": True,
        "message": "登入成功",
        "user": user
    })



# 使用者登出
@user_bp.route("/api/logout", methods=["POST"])
@login_required
def logout():
    session.clear()

    return jsonify({
        "success": True,
        "message": "登出成功"
    })


# 查詢目前登入狀態
@user_bp.route("/api/session", methods=["GET"])
def get_session():
    if "user_id" not in session:
        return jsonify({
            "success": True,
            "logged_in": False
        })

    return jsonify({
        "success": True,
        "logged_in": True,
        "user": {
            "user_id": session["user_id"],
            "username": session["username"],
            "role_id": session["role_id"],
            "role_name": session["role_name"]
        }
    })


# 查詢所有使用者（管理員）
@user_bp.route("/api/users", methods=["GET"])
@admin_required
def get_users():
    result = search_users()
    return jsonify(result)


# 新增使用者（管理員）
@user_bp.route("/api/users", methods=["POST"])
@admin_required
def create_user():
    data = request.get_json(silent=True) or {}

    result = add_user(
        data.get("username", ""),
        data.get("password", ""),
        data.get("role_id")
    )

    status_code = 201 if result["success"] else 400

    return jsonify(result), status_code


# 查詢角色（管理員）
@user_bp.route("/api/roles", methods=["GET"])
@admin_required
def get_roles():
    return jsonify(search_roles())


# 修改使用者角色（管理員）
@user_bp.route("/api/users/<int:user_id>/role", methods=["PUT"])
@admin_required
def update_role(user_id):
    data = request.get_json(silent=True) or {}
    new_role_id = data.get("role_id")

    # 禁止管理員修改自己的角色
    if user_id == session.get("user_id"):
        return jsonify({
            "success": False,
            "message": "不能修改自己的管理員角色"
        }), 400

    result = change_user_role(
        user_id,
        new_role_id
    )

    status_code = 200 if result["success"] else 400

    return jsonify(result), status_code


# 啟用或停用使用者（管理員）
@user_bp.route("/api/users/<int:user_id>/status", methods=["PUT"])
@admin_required
def update_status(user_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status", "")

    # 禁止管理員停用自己的帳號
    if (
        user_id == session.get("user_id")
        and status == "DISABLED"
    ):
        return jsonify({
            "success": False,
            "message": "不能停用自己的管理員帳號"
        }), 400

    result = change_user_status(user_id, status)

    status_code = 200 if result["success"] else 400

    return jsonify(result), status_code


# 修改使用者密碼（管理員）
@user_bp.route("/api/users/<int:user_id>/password", methods=["PUT"])
@admin_required
def update_password(user_id):
    data = request.get_json(silent=True) or {}

    result = change_user_password(
        user_id,
        data.get("new_password", "")
    )

    status_code = 200 if result["success"] else 400

    return jsonify(result), status_code

# 永久刪除使用者（管理員）
@user_bp.route("/api/users/<int:user_id>", methods=["DELETE"])
@admin_required
def delete_user(user_id):

    # 取得目前登入的管理員 ID
    current_user_id = session.get("user_id")

    # 呼叫 Service 執行刪除
    result = remove_user(
        user_id,
        current_user_id
    )

    status_code = 200 if result["success"] else 400

    return jsonify(result), status_code