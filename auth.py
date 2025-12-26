import bcrypt
import sqlite3
from db import get_connection


def signup(username, email, password):
    conn = get_connection()
    c = conn.cursor()

    try:
        pw_hash = bcrypt.hashpw(password.encode(
            'utf-8'), bcrypt.gensalt()).decode()
        c.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                  (username, email, pw_hash))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def login(username, password):
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT id,  password_hash FROM users WHERE username = ?", (username,))
    row = c.fetchone()
    conn.close()

    if row and bcrypt.checkpw(password.encode('utf-8'), row[1].encode()):
        return row[0]  # Return user ID
    return None
