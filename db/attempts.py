# db/attempts.py

from db.database import get_connection
from db.database import get_connection


def get_user_attempts(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT topic, score, created_at
        FROM attempts
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,))

    rows = cursor.fetchall()
    conn.close()

    return rows

def save_attempt(user_id, topic, score):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO attempts (user_id, topic, score)
    VALUES (?, ?, ?)
    """, (user_id, topic, score))

    conn.commit()
    conn.close()


def get_recent_attempts(user_id, limit=5):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT topic, score, created_at
    FROM attempts
    WHERE user_id = ?
    ORDER BY created_at DESC
    LIMIT ?
    """, (user_id, limit))

    rows = cursor.fetchall()
    conn.close()

    return rows