import sqlite3
from pathlib import Path
from utils.path_manager import DATABASE_FILE, ensure_directories

def get_connection():
    ensure_directories()
    return sqlite3.connect(DATABASE_FILE)

def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        selling_price REAL NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        customer_id INTEGER,
        quantity INTEGER,
        total REAL,
        payment REAL DEFAULT 0,
        balance REAL DEFAULT 0,
        date TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER,
        amount REAL,
        date TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        action TEXT,
        details TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    # Ensure migration: add payment and balance columns if missing (safe on existing DB)
    cursor.execute("PRAGMA table_info(sales)")
    cols = [r[1] for r in cursor.fetchall()]
    if 'payment' not in cols:
        try:
            cursor.execute("ALTER TABLE sales ADD COLUMN payment REAL DEFAULT 0")
        except Exception:
            pass
    if 'balance' not in cols:
        try:
            cursor.execute("ALTER TABLE sales ADD COLUMN balance REAL DEFAULT 0")
        except Exception:
            pass
    conn.commit()
    conn.close()
