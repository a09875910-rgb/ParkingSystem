
from datetime import datetime
import math


# 計算停車時間與費用
def calculate_parking_fee(record, current_time=None):

    entry_time = datetime.strptime(
        record["entry_time"],
        "%Y-%m-%d %H:%M:%S"
    )

    if current_time is None:
        current_time = datetime.now()

    # 計算停車分鐘數
    total_seconds = (current_time - entry_time).total_seconds()

    if total_seconds < 0:
        total_seconds = 0

    parking_minutes = math.ceil(total_seconds / 60)

    # 取得進場時的費率快照
    hourly_rate = record["hourly_rate_snapshot"]
    free_minutes = record["free_minutes_snapshot"]
    daily_cap = record["daily_cap_snapshot"]

    # 扣除免費停車時間
    chargeable_minutes = max(
        0,
        parking_minutes - free_minutes
    )

    # 每小時未滿一小時以一小時計算
    fee = math.ceil(chargeable_minutes / 60) * hourly_rate

    # 套用每日最高收費
    if daily_cap is not None and daily_cap > 0:
        fee = min(fee, daily_cap)

    return {
        "parking_minutes": parking_minutes,
        "hourly_rate": hourly_rate,
        "free_minutes": free_minutes,
        "amount": round(fee, 2),
        "entry_time": record["entry_time"],
        "current_time": current_time.strftime("%Y-%m-%d %H:%M:%S")
    }
