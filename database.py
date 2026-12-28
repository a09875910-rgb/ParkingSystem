
import sqlite3
import os
from pathlib import Path


# 取得專案根目錄
BASE_DIR = Path(__file__).resolve().parent

# 優先使用環境變數指定的資料庫位置
# 本機沒有設定時，使用原本的 database/parking.db
DB_PATH = Path(
    os.environ.get(
        "DATABASE_PATH",
        str(BASE_DIR / "database" / "parking.db")
    )
)


# 建立資料庫連線
def get_db_connection():

    # 確保資料庫資料夾存在
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    # 讓查詢結果可以使用欄位名稱取得資料
    conn.row_factory = sqlite3.Row

    # 啟用外鍵約束
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# 關閉資料庫連線
def close_db_connection(conn):

    if conn:
        conn.close()
