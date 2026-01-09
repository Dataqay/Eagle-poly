import sqlite3
import hashlib
from database.db import get_connection
from utils.audit import log_action
import logging

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(username, password, role="admin"):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    """)

    cur.execute("""
        INSERT OR IGNORE INTO users (username, password, role)
        VALUES (?, ?, ?)
    """, (username, hash_password(password), role))

    conn.commit()
    conn.close()
    try:
        # user creation during startup is a system action
        log_action('system', 'user.create', {'username': username, 'role': role})
    except Exception:
        logging.exception('Failed to log user.create')

def authenticate(username, password=None):
    """Authenticate by username only (password removed).
    Returns the user row (role) if the username exists, otherwise None.
    """
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT role FROM users
        WHERE username=?
    """, (username,))

    user = cur.fetchone()
    conn.close()
    return user
