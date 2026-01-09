from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pathlib import Path
from datetime import datetime

RECEIPT_DIR = Path("receipts")
RECEIPT_DIR.mkdir(exist_ok=True)

def generate_receipt(
    receipt_id,
    customer_name,
    product_name,
    quantity,
    total,
    payment_made,
    balance
):
    filename = RECEIPT_DIR / f"receipt_{receipt_id}.pdf"
    c = canvas.Canvas(str(filename), pagesize=A4)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, 800, "SALES RECEIPT")

    c.setFont("Helvetica", 10)
    c.drawString(50, 770, f"Receipt ID: {receipt_id}")
    c.drawString(50, 755, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    c.drawString(50, 720, f"Customer: {customer_name}")
    c.drawString(50, 700, f"Product: {product_name}")
    c.drawString(50, 680, f"Quantity: {quantity}")

    c.drawString(50, 650, f"Total Amount: ₦{total:.2f}")
    c.drawString(50, 630, f"Payment Made: ₦{payment_made:.2f}")
    c.drawString(50, 610, f"Balance Due: ₦{balance:.2f}")

    c.line(50, 590, 550, 590)
    c.drawString(50, 560, "Thank you for your business!")

    c.save()
    return filename
