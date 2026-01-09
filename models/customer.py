from database.db import get_connection
from utils.audit import log_action
from utils.session import get_current_user
import logging

class Customer:
    @staticmethod
    def add(name, phone):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO customers (name, phone) VALUES (?, ?)",
            (name, phone)
        )
        conn.commit()
        new_id = cur.lastrowid
        conn.close()
        try:
            log_action(get_current_user(), 'customer.add', {'id': new_id, 'name': name, 'phone': phone})
        except Exception:
            logging.exception('Failed to log customer.add')

    @staticmethod
    def all():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers")
        rows = cur.fetchall()
        conn.close()
        return rows

    @staticmethod
    def update(customer_id, name, phone):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE customers SET name=?, phone=? WHERE id=?",
            (name, phone, customer_id)
        )
        conn.commit()
        conn.close()
        try:
            log_action(get_current_user(), 'customer.update', {'id': customer_id, 'name': name, 'phone': phone})
        except Exception:
            logging.exception('Failed to log customer.update')

    @staticmethod
    def delete(customer_id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM customers WHERE id=?", (customer_id,))
        conn.commit()
        conn.close()
        try:
            log_action(get_current_user(), 'customer.delete', {'id': customer_id})
        except Exception:
            logging.exception('Failed to log customer.delete')
