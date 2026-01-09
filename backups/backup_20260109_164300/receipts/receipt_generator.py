from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import inch, cm
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from pathlib import Path
from datetime import datetime
import re
from utils.path_manager import RECEIPTS_DIR, ensure_directories

# ============================================================================
# COMPANY CONFIGURATION - Customize these details
# ============================================================================
COMPANY_CONFIG = {
    "name": "CMS Stock Manager",
    "address": "123 Business Street, Lagos, Nigeria",
    "phone": "+234 800 123 4567",
    "email": "info@cmsstockmanager.com",
    "website": "www.cmsstockmanager.com",
    "registration": "BN: 1234567"  # Business/Tax Registration Number
}

# Receipt styling
RECEIPT_WIDTH = 210  # mm (A4 width)
RECEIPT_HEIGHT = 297  # mm (A4 height)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _draw_header(c, width, height, margin):
    """Draw professional receipt header with company details"""
    y = height - margin
    
    # Company name
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width / 2, y, COMPANY_CONFIG["name"])
    y -= 18
    
    # Company details
    c.setFont("Helvetica", 8)
    details = [
        COMPANY_CONFIG["address"],
        f"Tel: {COMPANY_CONFIG['phone']} | Email: {COMPANY_CONFIG['email']}",
        f"Website: {COMPANY_CONFIG['website']} | {COMPANY_CONFIG['registration']}"
    ]
    for detail in details:
        c.drawCentredString(width / 2, y, detail)
        y -= 10
    
    y -= 5
    return y


def _draw_divider_line(c, x1, x2, y, style="solid", dash_length=3):
    """Draw a divider line (solid or dashed)"""
    if style == "dashed":
        c.setDash(dash_length, dash_length)
    c.setLineWidth(0.5)
    c.setStrokeColor(colors.HexColor("#333333"))
    c.line(x1, y, x2, y)
    c.setDash()  # Reset to solid


def _draw_label_value(c, label, value, y, x_label, x_value, width, font_size=10, 
                      label_bold=False, color=colors.black):
    """Draw aligned label-value pair (label left, value right)"""
    font_name = "Helvetica-Bold" if label_bold else "Helvetica"
    c.setFont(font_name, font_size)
    c.setFillColor(color)
    c.drawString(x_label, y, label)
    c.drawRightString(x_value, y, value)
    c.setFillColor(colors.black)
    return y - 15


def _format_currency(amount):
    """Format amount as Nigerian Naira with proper formatting"""
    return f"₦{amount:,.2f}"


# ============================================================================
# SALES RECEIPT - Full transaction with items breakdown
# ============================================================================

def generate_receipt(
    receipt_id,
    customer_name,
    product_name,
    quantity,
    total,
    payment_made,
    balance,
    unit_price=None,
    tax_rate=0.0,
    items=None  # Optional: list of dicts with 'name', 'qty', 'unit_price', 'amount'
):
    """
    Generate a professional sales receipt PDF.
    
    Args:
        receipt_id: Unique receipt identifier
        customer_name: Name of the customer
        product_name: Product name (used if items not provided)
        quantity: Quantity sold (used if items not provided)
        total: Total amount
        payment_made: Amount paid by customer
        balance: Outstanding balance
        unit_price: Unit price (optional, calculated if not provided)
        tax_rate: Tax/VAT rate (e.g., 0.075 for 7.5%)
        items: Optional list of line items for multi-item receipts
    
    Returns:
        str: Path to generated PDF file
    """
    ensure_directories()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = re.sub(r'[^A-Za-z0-9_-]', '_', str(customer_name or 'unknown'))
    cust_dir = RECEIPTS_DIR / safe_name
    cust_dir.mkdir(parents=True, exist_ok=True)
    filename = cust_dir / f"receipt_{receipt_id}_{timestamp}.pdf"

    c = canvas.Canvas(str(filename), pagesize=A4)
    width, height = A4
    margin = 40
    x_left = margin
    x_right = width - margin

    # Calculate subtotal and tax
    subtotal = total / (1 + tax_rate) if tax_rate > 0 else total
    tax_amount = total - subtotal if tax_rate > 0 else 0

    # === HEADER ===
    y = _draw_header(c, width, height, margin)
    y -= 5

    # === RECEIPT TYPE & INFO ===
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, y, "═══════════════════════════════════")
    y -= 15
    c.drawCentredString(width / 2, y, "SALES RECEIPT")
    y -= 15
    c.drawCentredString(width / 2, y, "═══════════════════════════════════")
    y -= 20

    # Receipt metadata
    c.setFont("Helvetica", 9)
    y = _draw_label_value(c, "Receipt #", str(receipt_id), y, x_left, x_right, width)
    
    now = datetime.now()
    y = _draw_label_value(c, "Date", now.strftime("%d %b %Y"), y, x_left, x_right, width)
    y = _draw_label_value(c, "Time", now.strftime("%I:%M %p"), y, x_left, x_right, width)
    y = _draw_label_value(c, "Customer", customer_name or "Walk-in", y, x_left, x_right, width)
    y -= 10

    # === ITEMS SECTION ===
    _draw_divider_line(c, x_left, x_right, y, style="dashed")
    y -= 15

    c.setFont("Helvetica-Bold", 10)
    c.drawString(x_left, y, "DESCRIPTION")
    c.drawRightString(x_left + 80, y, "QTY")
    c.drawRightString(x_left + 120, y, "PRICE")
    c.drawRightString(x_right, y, "AMOUNT")
    y -= 12

    _draw_divider_line(c, x_left, x_right, y, style="solid")
    y -= 12

    # Draw items (either from items list or single product)
    c.setFont("Helvetica", 9)
    if items:
        for item in items:
            item_name = item.get('name', '')
            item_qty = item.get('qty', 0)
            item_price = item.get('unit_price', 0)
            item_amount = item.get('amount', 0)
            
            c.drawString(x_left, y, item_name[:30])
            c.drawRightString(x_left + 80, y, str(item_qty))
            c.drawRightString(x_left + 120, y, _format_currency(item_price))
            c.drawRightString(x_right, y, _format_currency(item_amount))
            y -= 12
    else:
        # Single item display
        calc_unit_price = unit_price if unit_price else (subtotal / quantity if quantity > 0 else 0)
        c.drawString(x_left, y, product_name[:30])
        c.drawRightString(x_left + 80, y, str(quantity))
        c.drawRightString(x_left + 120, y, _format_currency(calc_unit_price))
        c.drawRightString(x_right, y, _format_currency(subtotal))
        y -= 12

    _draw_divider_line(c, x_left, x_right, y, style="solid")
    y -= 12

    # === TOTALS SECTION ===
    c.setFont("Helvetica", 9)
    y = _draw_label_value(c, "Subtotal", _format_currency(subtotal), y, x_left, x_right, width)

    if tax_rate > 0:
        tax_text = f"Tax/VAT ({tax_rate*100:.1f}%)"
        y = _draw_label_value(c, tax_text, _format_currency(tax_amount), y, x_left, x_right, width)

    y -= 5
    _draw_divider_line(c, x_left, x_right, y, style="dashed")
    y -= 12

    # Grand total - highlighted
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x_left, y, "TOTAL")
    c.setFillColor(colors.HexColor("#1a1a1a"))
    c.drawRightString(x_right, y, _format_currency(total))
    c.setFillColor(colors.black)
    y -= 18

    # Payment details
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.green)
    y = _draw_label_value(c, "Amount Paid", _format_currency(payment_made), y, x_left, x_right, 
                          width, font_size=10, label_bold=True, color=colors.green)
    c.setFillColor(colors.black)

    # Balance due - color coded
    balance_color = colors.red if balance > 0 else colors.green
    y = _draw_label_value(c, "Balance Due", _format_currency(balance), y, x_left, x_right, 
                          width, font_size=10, label_bold=True, color=balance_color)

    y -= 15
    _draw_divider_line(c, x_left, x_right, y, style="dashed")
    y -= 15

    # === FOOTER ===
    c.setFont("Helvetica", 10)
    c.drawCentredString(width / 2, y, "Thank you for your business!")
    y -= 12

    c.setFont("Helvetica", 8)
    c.drawCentredString(width / 2, y, "Goods sold are non-returnable unless faulty.")
    y -= 10
    c.drawCentredString(width / 2, y, "For inquiries, contact us via phone or email above.")
    y -= 12

    c.setFont("Helvetica-Oblique", 7)
    c.drawCentredString(width / 2, y, f"Generated: {now.strftime('%Y-%m-%d %H:%M:%S')}")

    c.save()
    return str(filename.resolve())


# ============================================================================
# PAYMENT RECEIPT - Customer payment towards outstanding balance
# ============================================================================

def generate_payment_receipt(payment_id, customer_name, amount, new_balance):
    """
    Generate a professional payment receipt.
    
    Args:
        payment_id: Unique payment identifier
        customer_name: Name of the customer making payment
        amount: Amount paid in this transaction
        new_balance: Outstanding balance after this payment
    
    Returns:
        str: Path to generated PDF file
    """
    ensure_directories()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = re.sub(r'[^A-Za-z0-9_-]', '_', str(customer_name or 'unknown'))
    cust_dir = RECEIPTS_DIR / safe_name
    cust_dir.mkdir(parents=True, exist_ok=True)
    filename = cust_dir / f"payment_{payment_id}_{timestamp}.pdf"

    c = canvas.Canvas(str(filename), pagesize=A4)
    width, height = A4
    margin = 40
    x_left = margin
    x_right = width - margin

    # === HEADER ===
    y = _draw_header(c, width, height, margin)
    y -= 10

    # === RECEIPT TYPE & INFO ===
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, y, "═══════════════════════════════════")
    y -= 15
    c.drawCentredString(width / 2, y, "PAYMENT RECEIPT")
    y -= 15
    c.drawCentredString(width / 2, y, "═══════════════════════════════════")
    y -= 20

    # Payment info
    c.setFont("Helvetica", 9)
    now = datetime.now()
    y = _draw_label_value(c, "Payment ID", str(payment_id), y, x_left, x_right, width)
    y = _draw_label_value(c, "Date", now.strftime("%d %b %Y"), y, x_left, x_right, width)
    y = _draw_label_value(c, "Time", now.strftime("%I:%M %p"), y, x_left, x_right, width)
    y = _draw_label_value(c, "Customer", customer_name, y, x_left, x_right, width)
    y -= 15

    # === PAYMENT DETAILS ===
    _draw_divider_line(c, x_left, x_right, y, style="dashed")
    y -= 15

    # Amount paid - highlighted in green
    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(colors.green)
    c.drawString(x_left, y, "Amount Paid")
    c.drawRightString(x_right, y, _format_currency(amount))
    c.setFillColor(colors.black)
    y -= 20

    # New balance - color coded
    c.setFont("Helvetica-Bold", 11)
    balance_color = colors.red if new_balance > 0 else colors.green
    balance_text = "Outstanding Balance" if new_balance > 0 else "Account Settled"
    c.setFillColor(balance_color)
    c.drawString(x_left, y, balance_text)
    c.drawRightString(x_right, y, _format_currency(new_balance))
    c.setFillColor(colors.black)
    y -= 20

    _draw_divider_line(c, x_left, x_right, y, style="dashed")
    y -= 15

    # Status message
    c.setFont("Helvetica", 10)
    if new_balance <= 0:
        c.setFillColor(colors.green)
        status = "✓ Your account is fully settled!"
        c.drawCentredString(width / 2, y, status)
    else:
        c.setFillColor(colors.HexColor("#d35400"))
        status = f"Remaining Balance: {_format_currency(new_balance)}"
        c.drawCentredString(width / 2, y, status)
    c.setFillColor(colors.black)
    y -= 18

    # === FOOTER ===
    c.setFont("Helvetica", 10)
    c.drawCentredString(width / 2, y, "Thank you for your payment!")
    y -= 12

    c.setFont("Helvetica", 8)
    c.drawCentredString(width / 2, y, "Payment receipt. Keep for your records.")
    y -= 12

    c.setFont("Helvetica-Oblique", 7)
    c.drawCentredString(width / 2, y, f"Generated: {now.strftime('%Y-%m-%d %H:%M:%S')}")

    c.save()
    return str(filename.resolve())


# ============================================================================
# DEBT NOTIFICATION - Record of debt added to account
# ============================================================================

def generate_debt_receipt(debt_id, customer_name, amount, previous_balance=0, new_balance=None):
    """
    Generate a professional debt notification receipt.
    
    Args:
        debt_id: Unique debt identifier
        customer_name: Name of the customer with debt
        amount: Amount of debt added
        previous_balance: Previous outstanding balance (optional)
        new_balance: New total outstanding balance (optional, calculated if not provided)
    
    Returns:
        str: Path to generated PDF file
    """
    ensure_directories()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = re.sub(r'[^A-Za-z0-9_-]', '_', str(customer_name or 'unknown'))
    cust_dir = RECEIPTS_DIR / safe_name
    cust_dir.mkdir(parents=True, exist_ok=True)
    filename = cust_dir / f"debt_{debt_id}_{timestamp}.pdf"

    if new_balance is None:
        new_balance = previous_balance + amount

    c = canvas.Canvas(str(filename), pagesize=A4)
    width, height = A4
    margin = 40
    x_left = margin
    x_right = width - margin

    # === HEADER ===
    y = _draw_header(c, width, height, margin)
    y -= 10

    # === RECEIPT TYPE & INFO ===
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, y, "═══════════════════════════════════")
    y -= 15
    c.drawCentredString(width / 2, y, "DEBT NOTIFICATION")
    y -= 15
    c.drawCentredString(width / 2, y, "═══════════════════════════════════")
    y -= 20

    # Debt info
    c.setFont("Helvetica", 9)
    now = datetime.now()
    y = _draw_label_value(c, "Debt ID", str(debt_id), y, x_left, x_right, width)
    y = _draw_label_value(c, "Date", now.strftime("%d %b %Y"), y, x_left, x_right, width)
    y = _draw_label_value(c, "Time", now.strftime("%I:%M %p"), y, x_left, x_right, width)
    y = _draw_label_value(c, "Customer", customer_name, y, x_left, x_right, width)
    y -= 15

    # === DEBT DETAILS ===
    _draw_divider_line(c, x_left, x_right, y, style="dashed")
    y -= 15

    # Previous balance
    if previous_balance > 0:
        c.setFont("Helvetica", 9)
        y = _draw_label_value(c, "Previous Balance", _format_currency(previous_balance), y, 
                              x_left, x_right, width)
    
    # Amount added
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.HexColor("#c0392b"))
    y = _draw_label_value(c, "Debt Added", _format_currency(amount), y, x_left, x_right, width, 
                          label_bold=True, color=colors.HexColor("#c0392b"))
    c.setFillColor(colors.black)

    y -= 5
    _draw_divider_line(c, x_left, x_right, y, style="dashed")
    y -= 12

    # Total outstanding
    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(colors.red)
    c.drawString(x_left, y, "NEW BALANCE DUE")
    c.drawRightString(x_right, y, _format_currency(new_balance))
    c.setFillColor(colors.black)
    y -= 20

    _draw_divider_line(c, x_left, x_right, y, style="dashed")
    y -= 15

    # Warning message
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.HexColor("#c0392b"))
    c.drawCentredString(width / 2, y, "⚠️  OUTSTANDING DEBT RECORDED")
    y -= 12
    c.setFillColor(colors.black)

    c.setFont("Helvetica", 8)
    c.drawCentredString(width / 2, y, "This is a record that the above debt amount has been")
    y -= 10
    c.drawCentredString(width / 2, y, "added to your account. Please settle at your earliest convenience.")
    y -= 12

    # Contact info
    c.setFont("Helvetica-Oblique", 8)
    c.drawCentredString(width / 2, y, f"For payment inquiries: {COMPANY_CONFIG['phone']}")
    y -= 12

    c.setFont("Helvetica-Oblique", 7)
    c.drawCentredString(width / 2, y, f"Generated: {now.strftime('%Y-%m-%d %H:%M:%S')}")

    c.save()
    return str(filename.resolve())