import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = "./database/sqlite.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # === [1] 월드컵 테이블 ===
    c.execute('''
    CREATE TABLE IF NOT EXISTS WorldCups (
        id INTEGER PRIMARY KEY,          -- 예: 1000, 2000, 3000 ...
        title TEXT NOT NULL,             -- 월드컵 이름
        description TEXT                 -- 월드컵 설명
    )
    ''')

    # === [2] 사진 테이블 ===
    c.execute('''
    CREATE TABLE IF NOT EXISTS Photos (
        id INTEGER PRIMARY KEY,          -- 예: 3001, 3002 ...
        name TEXT NOT NULL,              -- 사진 이름
        url TEXT NOT NULL,               -- 사진 경로(URL)
        worldcup_id INTEGER NOT NULL,    -- 소속 월드컵 ID
        FOREIGN KEY(worldcup_id) REFERENCES WorldCups(id)
    )
    ''')

    conn.commit()
    conn.close()
    print("새 데이터베이스 구조 생성 완료!")

if __name__ == "__main__":
    init_db()
