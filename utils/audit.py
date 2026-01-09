from database.db import get_connection
from datetime import datetime
import json
import csv
from pathlib import Path


def log_action(username, action, details: dict):
    """Record an audit entry into the database.
    details should be a JSON-serializable dict.
    """
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO audit (username, action, details, created_at) VALUES (?, ?, ?, ?)",
            (username, action, json.dumps(details, ensure_ascii=False), datetime.now().isoformat())
        )
        conn.commit()
    except Exception:
        # best-effort; don't crash app if audit logging fails
        pass
    finally:
        try:
            conn.close()
        except Exception:
            pass


def export_audit_csv(destination_path: str):
    """Export audit table to CSV. Returns Path to CSV file."""
    dest = Path(destination_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, username, action, details, created_at FROM audit ORDER BY created_at DESC")
        rows = cur.fetchall()
        with open(dest, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'username', 'action', 'details', 'created_at'])
            for r in rows:
                writer.writerow([r[0], r[1], r[2], r[3], r[4]])
        return dest.resolve()
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass
