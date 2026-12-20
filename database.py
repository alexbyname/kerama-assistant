import sqlite3

def init_db():
    with sqlite3.connect("bot_data.db") as con:
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            client_name TEXT,
            article TEXT,
            area REAL,
            boxes INTEGER,
            total_price REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_calculation(user_id, client_name, article, area, boxes, total_price):
    with sqlite3.connect("bot_data.db") as con:
        cur = con.cursor()
        cur.execute("""
            INSERT INTO calculations(user_id, client_name, article, area, boxes, total_price)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, client_name, article, area, boxes, total_price)
        )

        con.commit()

def get_user_calculations(user_id, limit=10) -> list:
    with sqlite3.connect("bot_data.db") as con:
        cur = con.cursor()
        res = cur.execute("SELECT * FROM calculations WHERE user_id = ? ORDER BY created_at DESC LIMIT ?", (user_id, limit))
        return res.fetchall()


if __name__ == "__main__":
    init_db()
    save_calculation(1, "Вася", "dd620540", 254, 25, 234000)
    print(get_user_calculations(1))