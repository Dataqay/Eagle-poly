from database.db import get_connection
from datetime import datetime
from utils.audit import log_action
from utils.session import get_current_user
import logging
from utils.backup import backup_to

class Payment:
    @staticmethod
    def record(customer_id, amount):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO payments (customer_id, amount, date)
            VALUES (?, ?, ?)
        """, (customer_id, amount, datetime.now()))
        conn.commit()
        payment_id = cur.lastrowid
        conn.close()
        try:
            log_action(get_current_user(), 'payment.record', {'id': payment_id, 'customer_id': customer_id, 'amount': amount})
        except Exception:
            logging.exception('Failed to log payment.record')
        # best-effort backup after recording a payment
        try:
            backup_to("backups")
        except Exception:
            logging.exception('Failed to run backup after payment.record')

        return payment_id

    @staticmethod
    def apply_payment_to_customer(customer_id, amount):
        """Record a payment and apply it to the customer's outstanding sales (FIFO).
        Returns (payment_id, allocations) where allocations is a list of
        (sale_id, applied_amount) tuples.
        """
        conn = get_connection()
        cur = conn.cursor()
        # record payment first
        cur.execute(
            """
            INSERT INTO payments (customer_id, amount, date)
            VALUES (?, ?, ?)
            """,
            (customer_id, amount, datetime.now())
        )
        conn.commit()
        payment_id = cur.lastrowid

        remaining = float(amount)
        allocations = []

        # fetch outstanding sales ordered by date (oldest first)
        cur.execute(
            "SELECT id, total, payment, balance FROM sales WHERE customer_id=? AND COALESCE(balance,0) > 0 ORDER BY date ASC",
            (customer_id,)
        )
        rows = cur.fetchall()
        for row in rows:
            if remaining <= 0:
                break
            sale_id = row[0]
            sale_balance = float(row[3] or 0)
            if sale_balance <= 0:
                continue
            apply_amt = min(remaining, sale_balance)
            # update sale payment and balance
            new_payment = (row[2] or 0) + apply_amt
            new_balance = sale_balance - apply_amt
            cur.execute("UPDATE sales SET payment=?, balance=? WHERE id=?", (new_payment, new_balance, sale_id))
            allocations.append((sale_id, apply_amt))
            remaining -= apply_amt

        conn.commit()
        conn.close()

        try:
            log_action(get_current_user(), 'payment.apply', {'payment_id': payment_id, 'customer_id': customer_id, 'amount': amount, 'allocations': allocations})
        except Exception:
            logging.exception('Failed to log payment.apply')

        # best-effort backup
        try:
            backup_to("backups")
        except Exception:
            logging.exception('Failed to run backup after payment.apply')

        return payment_id, allocations
