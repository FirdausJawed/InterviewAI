import sqlite3

DB_NAME = "interview.db"


# ---------------------------
# CONNECTION
# ---------------------------
def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


# ---------------------------
# INIT DB
# ---------------------------
def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # USERS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    # ATTEMPTS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        score INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


# ---------------------------
# USER AUTH
# ---------------------------
def get_or_create_user(email, password=None):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()

    if user:
        conn.close()
        return user[0]

    cursor.execute(
        "INSERT INTO users (email, password) VALUES (?, ?)",
        (email, password)
    )
    conn.commit()

    user_id = cursor.lastrowid
    conn.close()

    return user_id


def authenticate_user(email, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE email = ? AND password = ?",
        (email, password)
    )

    user = cursor.fetchone()
    conn.close()

    return user[0] if user else None


# ---------------------------
# ATTEMPTS (DASHBOARD)
# ---------------------------
def save_attempt(user_id, score):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO attempts (user_id, score) VALUES (?, ?)",
        (user_id, score)
    )

    conn.commit()
    conn.close()


def get_user_attempts(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT score, created_at FROM attempts WHERE user_id = ? ORDER BY created_at ASC",
        (user_id,)
    )

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "score": row[0],
            "created_at": row[1]
        }
        for row in rows
    ]