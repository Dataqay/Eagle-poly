from database.db import get_connection
from datetime import datetime

def log_action(username, action, details):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO audit (username, action, details, created_at)
        VALUES (?, ?, ?, ?)
    """, (username, action, str(details), datetime.now()))
    conn.commit()
    conn.close()

def export_audit_csv(path):
    import csv
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM audit ORDER BY created_at DESC")
    rows = cur.fetchall()
    headers = [i[0] for i in cur.description]
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    conn.close()
    return path
