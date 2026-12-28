
from database import get_db_connection


def init_db():

    conn = get_db_connection()

    # 建立資料表
    conn.executescript("""

    -- 1. 車輛資料表
    CREATE TABLE IF NOT EXISTS vehicles (
        vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate_number TEXT NOT NULL UNIQUE,
        vehicle_type TEXT,
        owner_note TEXT,
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );


    -- 2. 費率資料表
    CREATE TABLE IF NOT EXISTS rate_policies (
        rate_id INTEGER PRIMARY KEY AUTOINCREMENT,
        hourly_rate REAL NOT NULL CHECK(hourly_rate >= 0),
        free_minutes INTEGER NOT NULL DEFAULT 0
            CHECK(free_minutes >= 0),
        daily_cap REAL NOT NULL CHECK(daily_cap >= 0),
        effective_from TEXT NOT NULL,
        effective_to TEXT,
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );


    -- 3. 停車紀錄表
    CREATE TABLE IF NOT EXISTS parking_records (
        record_id INTEGER PRIMARY KEY AUTOINCREMENT,

        vehicle_id INTEGER NOT NULL,
        rate_id INTEGER NOT NULL,

        entry_time TEXT NOT NULL,
        exit_time TEXT,

        parking_minutes INTEGER DEFAULT 0,
        amount REAL NOT NULL DEFAULT 0,

        payment_status TEXT NOT NULL DEFAULT 'UNPAID'
            CHECK(payment_status IN ('UNPAID', 'PAID')),

        status TEXT NOT NULL DEFAULT 'PARKING'
            CHECK(status IN ('PARKING', 'COMPLETED')),

        hourly_rate_snapshot REAL NOT NULL,
        free_minutes_snapshot INTEGER NOT NULL,
        daily_cap_snapshot REAL NOT NULL,

        FOREIGN KEY (vehicle_id)
            REFERENCES vehicles(vehicle_id),

        FOREIGN KEY (rate_id)
            REFERENCES rate_policies(rate_id)
    );


    -- 4. 付款紀錄表
    CREATE TABLE IF NOT EXISTS payment_records (
        payment_id INTEGER PRIMARY KEY AUTOINCREMENT,

        record_id INTEGER NOT NULL,
        payment_method TEXT NOT NULL,

        paid_amount REAL NOT NULL
            CHECK(paid_amount >= 0),

        payment_status TEXT NOT NULL
            CHECK(payment_status IN ('SUCCESS', 'FAILED')),

        transaction_no TEXT NOT NULL UNIQUE,

        paid_time TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (record_id)
            REFERENCES parking_records(record_id)
    );


    -- 5. 角色資料表
    CREATE TABLE IF NOT EXISTS roles (
        role_id INTEGER PRIMARY KEY AUTOINCREMENT,
        role_name TEXT NOT NULL UNIQUE,
        permissions TEXT NOT NULL DEFAULT '[]'
    );


    -- 6. 使用者帳號表
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,

        role_id INTEGER NOT NULL,

        status TEXT NOT NULL DEFAULT 'ACTIVE'
            CHECK(status IN ('ACTIVE', 'DISABLED')),

        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (role_id)
            REFERENCES roles(role_id)
    );


    -- 建立查詢索引
    CREATE INDEX IF NOT EXISTS idx_vehicle_plate
    ON vehicles(plate_number);

    CREATE INDEX IF NOT EXISTS idx_parking_vehicle
    ON parking_records(vehicle_id);

    CREATE INDEX IF NOT EXISTS idx_parking_status
    ON parking_records(status);

    CREATE INDEX IF NOT EXISTS idx_payment_record
    ON payment_records(record_id);

    """)


    # 初始化三種使用者角色
    roles = [
        ("driver", '["UC1", "UC2", "UC3", "UC4"]'),
        ("manager", '["UC5", "UC6", "UC7"]'),
        ("admin", '["UC8"]')
    ]

    for role_name, permissions in roles:

        conn.execute(
            """
            INSERT OR IGNORE INTO roles
            (role_name, permissions)
            VALUES (?, ?)
            """,
            (role_name, permissions)
        )


    # 建立預設停車費率
    conn.execute(
        """
        INSERT INTO rate_policies
        (
            hourly_rate,
            free_minutes,
            daily_cap,
            effective_from
        )
        SELECT 30, 0, 300, '2026-01-01'
        WHERE NOT EXISTS (
            SELECT 1 FROM rate_policies
        )
        """
    )


    conn.commit()
    conn.close()

    print("資料庫初始化成功！")
    print("六張資料表已建立。")
    print("預設角色及停車費率已建立。")


if __name__ == "__main__":
    init_db()
