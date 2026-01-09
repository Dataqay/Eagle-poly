from database.db import get_connection
from datetime import datetime
from receipts.receipt_generator import generate_receipt
from models.payment import Payment
from utils.audit import log_action
from utils.session import get_current_user
import logging
from utils.backup import backup_to

class Sale:
    @staticmethod
    def record(product_id, customer_id, quantity, total, payment=0, balance=0,
               customer_name=None, product_name=None):
        """Record a sale, store payment and balance in sales table,
        optionally generate a receipt and create a payment entry.
        """
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO sales (product_id, customer_id, quantity, total, payment, balance, date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (product_id, customer_id, quantity, total, payment, balance, datetime.now().isoformat()))

        sale_id = cur.lastrowid
        conn.commit()
        conn.close()

        # Record payment in payments table if a payment was made
        try:
            if payment and payment > 0:
                Payment.record(customer_id, payment)
        except Exception:
            pass

        # Generate receipt only if we have the necessary info
        receipt_path = None
        if customer_name is not None and product_name is not None:
            try:
                receipt_path = generate_receipt(
                    sale_id,
                    customer_name,
                    product_name,
                    quantity,
                    total,
                    payment,
                    balance
                )
            except Exception:
                receipt_path = None
        try:
            log_action(get_current_user(), 'sale.record', {'sale_id': sale_id, 'product_id': product_id, 'customer_id': customer_id, 'quantity': quantity, 'total': total, 'payment': payment, 'balance': balance})
        except Exception:
            logging.exception('Failed to log sale.record')

        # best-effort backup after recording a sale
        try:
            backup_to("backups")
        except Exception:
            logging.exception('Failed to run backup after sale.record')

        return sale_id, receipt_path

    @staticmethod
    def delete(sale_id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM sales WHERE id=?", (sale_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def update_payment(sale_id, payment_amount):
        conn = get_connection()
        cur = conn.cursor()
        # fetch current sale info including customer_id
        cur.execute("SELECT total, payment, customer_id FROM sales WHERE id=?", (sale_id,))
        row = cur.fetchone()
        if not row:
            conn.close()
            return False
        total, current_payment, customer_id = row
        new_payment = (current_payment or 0) + payment_amount
        new_balance = total - new_payment
        cur.execute("UPDATE sales SET payment=?, balance=? WHERE id=?", (new_payment, new_balance, sale_id))
        conn.commit()
        conn.close()

        # record the payment in payments table
        try:
            Payment.record(customer_id, payment_amount)
        except Exception:
            pass

        return True

    @staticmethod
    def add_debt(customer_id, amount):
        """Create a debt-only sale (no product) for a customer."""
        from datetime import datetime
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO sales (product_id, customer_id, quantity, total, payment, balance, date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (None, customer_id, 0, amount, 0, amount, datetime.now().isoformat()))
        sale_id = cur.lastrowid
        conn.commit()
        conn.close()

        try:
            log_action(get_current_user(), 'sale.add_debt', {'sale_id': sale_id, 'customer_id': customer_id, 'amount': amount})
        except Exception:
            logging.exception('Failed to log sale.add_debt')

        try:
            backup_to("backups")
        except Exception:
            logging.exception('Failed to run backup after sale.add_debt')

        return sale_id
