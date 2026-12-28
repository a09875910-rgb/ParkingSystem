
from database import get_db_connection

conn = get_db_connection()

print("===== 一、所有停車紀錄 =====")

cursor = conn.execute("""
    SELECT
        p.record_id,
        v.plate_number,
        p.payment_status,
        p.amount,
        p.status,
        p.entry_time,
        p.exit_time
    FROM parking_records p
    JOIN vehicles v
        ON p.vehicle_id = v.vehicle_id
    ORDER BY p.record_id
""")

for row in cursor.fetchall():
    print(dict(row))


print("\n===== 二、所有付款紀錄 =====")

cursor = conn.execute("""
    SELECT
        payment_id,
        record_id,
        payment_method,
        paid_amount,
        payment_status,
        transaction_no,
        paid_time
    FROM payment_records
    ORDER BY payment_id
""")

for row in cursor.fetchall():
    print(dict(row))


print("\n===== 三、資料庫一致性檢查 =====")

checks = [
    (
        "已付款但沒有成功付款紀錄",
        """
        SELECT p.record_id
        FROM parking_records p
        WHERE p.payment_status = 'PAID'
        AND NOT EXISTS (
            SELECT 1
            FROM payment_records pr
            WHERE pr.record_id = p.record_id
            AND pr.payment_status = 'SUCCESS'
        )
        """
    ),
    (
        "未付款卻存在成功付款紀錄",
        """
        SELECT p.record_id
        FROM parking_records p
        WHERE p.payment_status = 'UNPAID'
        AND EXISTS (
            SELECT 1
            FROM payment_records pr
            WHERE pr.record_id = p.record_id
            AND pr.payment_status = 'SUCCESS'
        )
        """
    ),
    (
        "付款金額與停車紀錄金額不一致",
        """
        SELECT p.record_id
        FROM parking_records p
        WHERE p.payment_status = 'PAID'
        AND EXISTS (
            SELECT 1
            FROM payment_records pr
            WHERE pr.record_id = p.record_id
            AND pr.payment_status = 'SUCCESS'
            AND ABS(pr.paid_amount - p.amount) > 0.01
        )
        """
    ),
    (
        "已完成出場但沒有出場時間",
        """
        SELECT record_id
        FROM parking_records
        WHERE status = 'COMPLETED'
        AND exit_time IS NULL
        """
    ),
    (
        "仍在停車中卻已有出場時間",
        """
        SELECT record_id
        FROM parking_records
        WHERE status = 'PARKING'
        AND exit_time IS NOT NULL
        """
    )
]

for title, sql in checks:
    rows = conn.execute(sql).fetchall()

    if rows:
        print(f"[異常] {title}")
        for row in rows:
            print("  紀錄編號：", row["record_id"])
    else:
        print(f"[正常] {title}：沒有發現異常")


print("\n===== 四、停車費率資料 =====")

cursor = conn.execute("""
    SELECT *
    FROM rate_policies
    ORDER BY rate_id
""")

for row in cursor.fetchall():
    print(dict(row))


conn.close()

print("\n===== 檢查完成（僅讀取，未修改資料） =====")
