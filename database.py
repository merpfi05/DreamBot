import sqlite3

DB_NAME = "dreams.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dreams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            dream_text TEXT NOT NULL,
            answers TEXT,
            interpretation TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_dream(user_id, dream_text, answers, interpretation):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO dreams (user_id, dream_text, answers, interpretation)
        VALUES (?, ?, ?, ?)
    """, (user_id, dream_text, str(answers), interpretation))
    conn.commit()
    conn.close()