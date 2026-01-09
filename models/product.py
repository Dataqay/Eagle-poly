from database.db import get_connection
from utils.audit import log_action
from utils.session import get_current_user
import logging

class Product:
    @staticmethod
    def add(name, quantity, price):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO products (name, quantity, selling_price) VALUES (?, ?, ?)",
            (name, quantity, price)
        )
        conn.commit()
        new_id = cur.lastrowid
        conn.close()
        try:
            log_action(get_current_user(), 'product.add', {'id': new_id, 'name': name, 'quantity': quantity, 'price': price})
        except Exception:
            logging.exception('Failed to log product.add')

    @staticmethod
    def all():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM products")
        rows = cur.fetchall()
        conn.close()
        return rows

    @staticmethod
    def update_quantity(product_id, new_qty):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE products SET quantity=? WHERE id=?",
            (new_qty, product_id)
        )
        conn.commit()
        conn.close()
        try:
            log_action(get_current_user(), 'product.update_quantity', {'id': product_id, 'quantity': new_qty})
        except Exception:
            logging.exception('Failed to log product.update_quantity')

    @staticmethod
    def update(product_id, name, quantity, price):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE products SET name=?, quantity=?, selling_price=? WHERE id=?",
            (name, quantity, price, product_id)
        )
        conn.commit()
        conn.close()
        try:
            log_action(get_current_user(), 'product.update', {'id': product_id, 'name': name, 'quantity': quantity, 'price': price})
        except Exception:
            logging.exception('Failed to log product.update')

    @staticmethod
    def delete(product_id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM products WHERE id=?", (product_id,))
        conn.commit()
        conn.close()
        try:
            log_action(get_current_user(), 'product.delete', {'id': product_id})
        except Exception:
            logging.exception('Failed to log product.delete')

