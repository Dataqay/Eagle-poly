from reportlab.lib.pagesizes import A4 # pyright: ignore[reportMissingModuleSource]
from reportlab.lib.units import inch # pyright: ignore[reportMissingModuleSource]
from reportlab.pdfgen import canvas # pyright: ignore[reportMissingModuleSource]
from reportlab.lib import colors # pyright: ignore[reportMissingModuleSource]
from pathlib import Path
from datetime import datetime
import re
from utils.path_manager import RECEIPTS_DIR, ensure_directories

def generate_receipt(
    receipt_id,
    customer_name,
    product_name,
    quantity,
    total,
    payment_made,
    balance
):
    ensure_directories()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    # create per-customer subfolder
    safe_name = re.sub(r'[^A-Za-z0-9_-]', '_', str(customer_name)) if customer_name else 'unknown'
    cust_dir = RECEIPTS_DIR / safe_name
    cust_dir.mkdir(parents=True, exist_ok=True)
    filename = cust_dir / f"receipt_{receipt_id}_{timestamp}.pdf"
    c = canvas.Canvas(str(filename), pagesize=A4)
    width, height = A4

    # Header
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, height - 50, "SALES RECEIPT")
    
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(width/2, height - 75, "CMS Stock Manager")
    
    c.setFont("Helvetica", 9)
    c.drawCentredString(width/2, height - 90, "Receipt Generated: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

    # Separator line
    c.line(40, height - 110, width - 40, height - 110)

    # Receipt Details
    y_pos = height - 140
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y_pos, f"Receipt ID: ")
    c.setFont("Helvetica", 11)
    c.drawString(150, y_pos, f"{receipt_id}")

    y_pos -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y_pos, f"Customer Name:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y_pos, f"{customer_name}")

    y_pos -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y_pos, f"Product:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y_pos, f"{product_name}")

    y_pos -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y_pos, f"Quantity:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y_pos, f"{quantity} units")

    # Separator line
    y_pos -= 25
    c.line(40, y_pos, width - 40, y_pos)

    # Financial Summary
    y_pos -= 25
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_pos, "Total Amount:")
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(width - 50, y_pos, f"₦{total:.2f}")

    y_pos -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_pos, "Payment Made:")
    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(colors.green)
    c.drawRightString(width - 50, y_pos, f"₦{payment_made:.2f}")
    c.setFillColor(colors.black)

    y_pos -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_pos, "Balance Due:")
    if balance > 0:
        c.setFillColor(colors.red)
    else:
        c.setFillColor(colors.green)
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(width - 50, y_pos, f"₦{balance:.2f}")
    c.setFillColor(colors.black)

    # Footer
    y_pos -= 40
    c.line(40, y_pos, width - 40, y_pos)
    y_pos -= 15
    c.setFont("Helvetica", 10)
    c.drawCentredString(width/2, y_pos, "Thank you for your business!")
    c.setFont("Helvetica", 8)
    c.drawCentredString(width/2, y_pos - 15, "Please retain this receipt for your records")

    c.save()
    # return absolute path as string
    return str(filename.resolve())


def generate_payment_receipt(payment_id, customer_name, amount, balance):
    """Generate a simple payment receipt showing amount paid and remaining balance.
    Returns the absolute filepath string of the generated PDF.
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = re.sub(r'[^A-Za-z0-9_-]', '_', str(customer_name)) if customer_name else 'unknown'
    cust_dir = RECEIPT_DIR / safe_name
    cust_dir.mkdir(parents=True, exist_ok=True)
    filename = cust_dir / f"payment_{payment_id}_{timestamp}.pdf"
    c = canvas.Canvas(str(filename), pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, height - 50, "PAYMENT RECEIPT")

    c.setFont("Helvetica", 10)
    c.drawCentredString(width/2, height - 75, "CMS Stock Manager")
    c.drawCentredString(width/2, height - 90, "Generated: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

    y = height - 140
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Payment ID:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y, str(payment_id))

    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Customer:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y, customer_name)

    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Amount Paid:")
    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(colors.green)
    c.drawRightString(width - 50, y, f"₦{amount:.2f}")
    c.setFillColor(colors.black)

    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Remaining Balance:")
    if balance > 0:
        c.setFillColor(colors.red)
    else:
        c.setFillColor(colors.green)
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(width - 50, y, f"₦{balance:.2f}")
    c.setFillColor(colors.black)

    y -= 40
    c.line(40, y, width - 40, y)
    y -= 15
    c.setFont("Helvetica", 9)
    c.drawCentredString(width/2, y, "Thank you for your payment")

    c.save()
    return str(filename.resolve())


def generate_debt_receipt(debt_id, customer_name, amount):
    """Generate a debt confirmation receipt for added debt.
    Returns the absolute filepath string of the generated PDF.
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = re.sub(r'[^A-Za-z0-9_-]', '_', str(customer_name)) if customer_name else 'unknown'
    cust_dir = RECEIPT_DIR / safe_name
    cust_dir.mkdir(parents=True, exist_ok=True)
    filename = cust_dir / f"debt_{debt_id}_{timestamp}.pdf"
    c = canvas.Canvas(str(filename), pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, height - 50, "DEBT NOTIFICATION")

    c.setFont("Helvetica", 10)
    c.drawCentredString(width/2, height - 75, "CMS Stock Manager")
    c.drawCentredString(width/2, height - 90, "Generated: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

    y = height - 140
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Debt ID:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y, str(debt_id))

    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Customer:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y, customer_name)

    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Amount Owed:")
    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(colors.red)
    c.drawRightString(width - 50, y, f"₦{amount:.2f}")
    c.setFillColor(colors.black)

    y -= 40
    c.line(40, y, width - 40, y)
    y -= 15
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(width/2, y, "Debt Record Confirmation")
    c.setFont("Helvetica", 9)
    y -= 15
    c.drawCentredString(width/2, y, "This is a record that the above amount has been")
    c.drawCentredString(width/2, y - 12, "added to the customer's account as debt.")

    c.save()
    return str(filename.resolve())

def generate_receipt(
    receipt_id,
    customer_name,
    product_name,
    quantity,
    total,
    payment_made,
    balance
):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    # create per-customer subfolder
    safe_name = re.sub(r'[^A-Za-z0-9_-]', '_', str(customer_name)) if customer_name else 'unknown'
    cust_dir = RECEIPT_DIR / safe_name
    cust_dir.mkdir(parents=True, exist_ok=True)
    filename = cust_dir / f"receipt_{receipt_id}_{timestamp}.pdf"
    c = canvas.Canvas(str(filename), pagesize=A4)
    width, height = A4

    # Header
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, height - 50, "SALES RECEIPT")
    
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(width/2, height - 75, "CMS Stock Manager")
    
    c.setFont("Helvetica", 9)
    c.drawCentredString(width/2, height - 90, "Receipt Generated: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

    # Separator line
    c.line(40, height - 110, width - 40, height - 110)

    # Receipt Details
    y_pos = height - 140
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y_pos, f"Receipt ID: ")
    c.setFont("Helvetica", 11)
    c.drawString(150, y_pos, f"{receipt_id}")

    y_pos -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y_pos, f"Customer Name:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y_pos, f"{customer_name}")

    y_pos -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y_pos, f"Product:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y_pos, f"{product_name}")

    y_pos -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y_pos, f"Quantity:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y_pos, f"{quantity} units")

    # Separator line
    y_pos -= 25
    c.line(40, y_pos, width - 40, y_pos)

    # Financial Summary
    y_pos -= 25
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_pos, "Total Amount:")
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(width - 50, y_pos, f"₦{total:.2f}")

    y_pos -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_pos, "Payment Made:")
    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(colors.green)
    c.drawRightString(width - 50, y_pos, f"₦{payment_made:.2f}")
    c.setFillColor(colors.black)

    y_pos -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_pos, "Balance Due:")
    if balance > 0:
        c.setFillColor(colors.red)
    else:
        c.setFillColor(colors.green)
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(width - 50, y_pos, f"₦{balance:.2f}")
    c.setFillColor(colors.black)

    # Footer
    y_pos -= 40
    c.line(40, y_pos, width - 40, y_pos)
    y_pos -= 15
    c.setFont("Helvetica", 10)
    c.drawCentredString(width/2, y_pos, "Thank you for your business!")
    c.setFont("Helvetica", 8)
    c.drawCentredString(width/2, y_pos - 15, "Please retain this receipt for your records")

    c.save()
    # return absolute path as string
    return str(filename.resolve())


def generate_payment_receipt(payment_id, customer_name, amount, balance):
    """Generate a simple payment receipt showing amount paid and remaining balance.
    Returns the absolute filepath string of the generated PDF.
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = re.sub(r'[^A-Za-z0-9_-]', '_', str(customer_name)) if customer_name else 'unknown'
    cust_dir = RECEIPT_DIR / safe_name
    cust_dir.mkdir(parents=True, exist_ok=True)
    filename = cust_dir / f"payment_{payment_id}_{timestamp}.pdf"
    c = canvas.Canvas(str(filename), pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, height - 50, "PAYMENT RECEIPT")

    c.setFont("Helvetica", 10)
    c.drawCentredString(width/2, height - 75, "CMS Stock Manager")
    c.drawCentredString(width/2, height - 90, "Generated: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

    y = height - 140
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Payment ID:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y, str(payment_id))

    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Customer:")
    c.setFont("Helvetica", 11)
    c.drawString(150, y, customer_name)

    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Amount Paid:")
    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(colors.green)
    c.drawRightString(width - 50, y, f"₦{amount:.2f}")
    c.setFillColor(colors.black)

    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Remaining Balance:")
    if balance > 0:
        c.setFillColor(colors.red)
    else:
        c.setFillColor(colors.green)
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(width - 50, y, f"₦{balance:.2f}")
    c.setFillColor(colors.black)

    y -= 40
    c.line(40, y, width - 40, y)
    y -= 15
    c.setFont("Helvetica", 9)
    c.drawCentredString(width/2, y, "Thank you for your payment")

    c.save()
    return str(filename.resolve())
