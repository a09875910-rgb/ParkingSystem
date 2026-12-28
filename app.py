from controllers.parking_fee_controller import parking_fee_bp
from flask import Flask, render_template, jsonify, session, redirect, url_for, abort
from functools import wraps
import os
from controllers.vehicle_controller import vehicle_bp
from controllers.payment_controller import payment_bp
from controllers.parking_record_controller import parking_record_bp
from controllers.rate_policy_controller import rate_policy_bp
from controllers.user_controller import user_bp
from models.user import get_user_by_id, get_role_by_id
from init_db import init_db
from bootstrap_admin import bootstrap_admin


app = Flask(__name__)

# 啟動時自動初始化資料庫
init_db()

# 啟動時自動建立初始系統管理員
bootstrap_admin()

# UC8：Session 登入狀態設定
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(32)

# Session Cookie 安全設定
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# UC8：檢查登入狀態、帳號狀態與角色
def role_required(required_role):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):

            if required_role == "manager":
                login_url = url_for("manager_login_page")
            elif required_role == "admin":
                login_url = url_for("admin_login_page")
            else:
                login_url = url_for("login_page")

            if "user_id" not in session:
                return redirect(login_url)

            user = get_user_by_id(session["user_id"])

            if not user or user["status"] != "ACTIVE":
                session.clear()
                return redirect(login_url)

            role = get_role_by_id(user["role_id"])

            if not role:
                session.clear()
                return redirect(login_url)

            if (
                session.get("role_id") != user["role_id"]
                or session.get("role_name") != role["role_name"]
            ):
                session.clear()
                return redirect(login_url)

            if role["role_name"] != required_role:
                abort(403)

            return func(*args, **kwargs)

        return wrapper
    return decorator

# 註冊車牌辨識 Blueprint
app.register_blueprint(vehicle_bp)
app.register_blueprint(parking_fee_bp)
app.register_blueprint(payment_bp)
app.register_blueprint(parking_record_bp)
app.register_blueprint(rate_policy_bp)
app.register_blueprint(user_bp)

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/parking-fee")
def parking_fee_page():
    return render_template("driver/parking_fee.html")


@app.route("/payment")
def payment_page():
    return render_template("driver/payment.html")


# UC4：查詢繳費紀錄頁面
@app.route("/payment-history")
def payment_history_page():
    return render_template("driver/payment_history.html")


# UC5：車輛進出紀錄頁面
@app.route("/parking-records")
@role_required("manager")
def parking_records_page():
    return render_template("manager/parking_records.html")


# UC6：停車費率管理頁面
@app.route("/rate-management")
@role_required("manager")
def rate_management():
    return render_template("manager/rate_management.html")


# UC7：車輛管理頁面
@app.route("/vehicle-management")
@role_required("manager")
def vehicle_management():
    return render_template("manager/vehicle_management.html")


# UC8：使用者管理頁面
@app.route("/user-management")
@role_required("admin")
def user_management():
    return render_template("manager/user_management.html")


# UC8：使用者登入頁面
@app.route("/login")
def login_page():
    return render_template("login.html")

@app.route("/login/manager")
def manager_login_page():
    return render_template("login.html", login_role="manager")


@app.route("/login/admin")
def admin_login_page():
    return render_template("login.html", login_role="admin")


# 停車場管理員首頁
@app.route("/manager")
@role_required("manager")
def manager_page():
    return render_template("manager/index.html")

@app.route("/health")
def health():
    return jsonify({
        "status": "success",
        "message": "Parking System Backend is running!"
    })




if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)

    