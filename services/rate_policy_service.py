
from datetime import datetime

from models.rate_policy import (
    get_all_rate_policies,
    create_rate_policy,
    update_rate_policy,
    activate_rate_policy
)


# 驗證費率資料
def validate_rate_data(data):

    try:
        hourly_rate = float(data.get("hourly_rate"))
        free_minutes = int(data.get("free_minutes"))
        daily_cap = float(data.get("daily_cap"))

        effective_from = data.get("effective_from")
        effective_to = data.get("effective_to")

        if hourly_rate <= 0:
            return None, "每小時費率必須大於 0"

        if free_minutes < 0:
            return None, "免費停車時間不可小於 0"

        if daily_cap < 0:
            return None, "每日最高收費不可小於 0"

        # 驗證日期格式
        start_date = datetime.strptime(
            effective_from, "%Y-%m-%d"
        ).date()

        if effective_to:
            end_date = datetime.strptime(
                effective_to, "%Y-%m-%d"
            ).date()

            if end_date < start_date:
                return None, "失效日期不可早於生效日期"

        return {
            "hourly_rate": hourly_rate,
            "free_minutes": free_minutes,
            "daily_cap": daily_cap,
            "effective_from": effective_from,
            "effective_to": effective_to
        }, None

    except (ValueError, TypeError):
        return None, "請輸入正確的費率及日期資料"


# 查詢所有費率
def search_all_rate_policies():

    rates = get_all_rate_policies()

    if rates is None:
        return {
            "success": False,
            "message": "查詢費率失敗"
        }

    return {
        "success": True,
        "message": "查詢成功",
        "data": rates
    }


# 新增費率
def add_rate_policy(data):

    validated_data, error = validate_rate_data(data)

    if error:
        return {
            "success": False,
            "message": error
        }

    # 新增費率時預設不啟用，避免影響目前收費規則
    rate_id = create_rate_policy(
        validated_data["hourly_rate"],
        validated_data["free_minutes"],
        validated_data["daily_cap"],
        validated_data["effective_from"],
        validated_data["effective_to"],
        0
    )

    if rate_id is None:
        return {
            "success": False,
            "message": "新增費率失敗"
        }

    return {
        "success": True,
        "message": "新增費率成功",
        "data": {
            "rate_id": rate_id
        }
    }


# 修改費率
def edit_rate_policy(rate_id, data):

    validated_data, error = validate_rate_data(data)

    if error:
        return {
            "success": False,
            "message": error
        }

    success = update_rate_policy(
        rate_id,
        validated_data["hourly_rate"],
        validated_data["free_minutes"],
        validated_data["daily_cap"],
        validated_data["effective_from"],
        validated_data["effective_to"]
    )

    if not success:
        return {
            "success": False,
            "message": "修改費率失敗，請確認費率編號是否存在"
        }

    return {
        "success": True,
        "message": "修改費率成功"
    }


# 啟用費率
def enable_rate_policy(rate_id):

    success = activate_rate_policy(rate_id)

    if not success:
        return {
            "success": False,
            "message": "啟用費率失敗，請確認費率編號是否存在"
        }

    return {
        "success": True,
        "message": "啟用費率成功"
    }
