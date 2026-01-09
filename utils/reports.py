from reportlab.lib.pagesizes import A4 # pyright: ignore[reportMissingModuleSource]
from reportlab.pdfgen import canvas # pyright: ignore[reportMissingModuleSource]
from database.db import get_connection
from pathlib import Path
from datetime import datetime
from utils.path_manager import REPORTS_DIR, ensure_directories

def daily_sales_report():
    ensure_directories()
    conn = get_connection()
    cur = conn.cursor()

    today = datetime.now().date()
    cur.execute("""
        SELECT SUM(total) FROM sales
        WHERE date LIKE ?
    """, (f"{today}%",))

    total_sales = cur.fetchone()[0] or 0
    conn.close()

    file = REPORT_DIR / f"daily_sales_{today}.pdf"
    c = canvas.Canvas(str(file), pagesize=A4)
    c.drawString(50, 800, "DAILY SALES REPORT")
    c.drawString(50, 760, f"Date: {today}")
    c.drawString(50, 720, f"Total Sales: ₦{total_sales:.2f}")
    c.save()

    return file

def monthly_sales_report():
    conn = get_connection()
    cur = conn.cursor()

    month = datetime.now().strftime("%Y-%m")
    cur.execute("""
        SELECT SUM(total) FROM sales
        WHERE date LIKE ?
    """, (f"{month}%",))

    total_sales = cur.fetchone()[0] or 0
    conn.close()

    file = REPORT_DIR / f"monthly_sales_{month}.pdf"
    c = canvas.Canvas(str(file), pagesize=A4)
    c.drawString(50, 800, "MONTHLY SALES REPORT")
    c.drawString(50, 760, f"Month: {month}")
    c.drawString(50, 720, f"Total Sales: ₦{total_sales:.2f}")
    c.save()

    return file

def low_stock_report(threshold=5):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT name, quantity FROM products
        WHERE quantity <= ?
    """, (threshold,))

    items = cur.fetchall()
    conn.close()

    file = REPORT_DIR / "low_stock_report.pdf"
    c = canvas.Canvas(str(file), pagesize=A4)
    c.drawString(50, 800, "LOW STOCK REPORT")

    y = 760
    for name, qty in items:
        c.drawString(50, y, f"{name} - Remaining: {qty}")
        y -= 20

    c.save()
    return file
