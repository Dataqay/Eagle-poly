from PyQt5.QtWidgets import (
    QMainWindow, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QLabel, QLineEdit, QSpinBox, 
    QDoubleSpinBox, QComboBox, QMessageBox, QHeaderView, QFormLayout,
    QDialogButtonBox, QTextEdit, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal, QDateTime
from PyQt5.QtGui import QFont, QColor, QIcon
from datetime import datetime, date
from models.product import Product
from models.customer import Customer
from models.sale import Sale
from models.payment import Payment
from database.db import get_connection
from receipts.receipt_generator import (
    generate_receipt, generate_payment_receipt, generate_debt_receipt
)
import logging
from utils.audit import log_action, export_audit_csv
from utils.session import get_current_user, set_current_user

logger = logging.getLogger(__name__)


# ============ DIALOG CLASSES (Module Level) ============

class PartialPaymentDialog(QDialog):
    def __init__(self, parent, sale_id, customer_id, current_balance):
        super().__init__(parent)
        self.setWindowTitle("Record Partial Payment")
        self.setGeometry(100, 100, 450, 300)
        self.sale_id = sale_id
        self.customer_id = customer_id
        self.current_balance = current_balance
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout()
        
        balance_label = QLabel(f"Current Balance: ₦{self.current_balance:,.2f}")
        balance_label.setStyleSheet("font-weight: bold; color: red;")
        layout.addRow("Outstanding Debt:", balance_label)
        
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMaximum(99999999999)
        self.amount_input.setDecimals(2)
        self.amount_input.setValue(self.current_balance)
        layout.addRow("Payment Amount:", self.amount_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)


class DebtSettlementDialog(QDialog):
    def __init__(self, parent, customer_name, debt_amount):
        super().__init__(parent)
        self.setWindowTitle(f"Settle Debt - {customer_name}")
        self.setGeometry(100, 100, 450, 300)
        self.customer_name = customer_name
        self.debt_amount = debt_amount
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout()
        
        customer_label = QLabel(self.customer_name)
        customer_label.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addRow("Customer:", customer_label)
        
        debt_label = QLabel(f"₦{self.debt_amount:,.2f}")
        debt_label.setStyleSheet("color: red; font-weight: bold; font-size: 14px;")
        layout.addRow("Outstanding Debt:", debt_label)
        
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMaximum(99999999999)
        self.amount_input.setDecimals(2)
        self.amount_input.setValue(self.debt_amount)
        layout.addRow("Payment Amount:", self.amount_input)
        
        note_text = QTextEdit()
        note_text.setPlaceholderText("Optional payment note...")
        note_text.setMaximumHeight(80)
        layout.addRow("Note:", note_text)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)


class AddProductDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Add Product")
        self.setGeometry(100, 100, 400, 250)
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.qty_input = QSpinBox()
        self.qty_input.setMaximum(999999999)
        self.price_input = QDoubleSpinBox()
        self.price_input.setMaximum(99999999999)
        self.price_input.setDecimals(2)
        
        layout.addRow("Product Name:", self.name_input)
        layout.addRow("Quantity:", self.qty_input)
        layout.addRow("Selling Price:", self.price_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)


class EditProductDialog(QDialog):
    def __init__(self, parent, product):
        super().__init__(parent)
        self.setWindowTitle("Edit Product")
        self.setGeometry(100, 100, 400, 250)
        self.product = product
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setText(self.product[1])
        self.qty_input = QSpinBox()
        self.qty_input.setMaximum(999999999)
        self.qty_input.setValue(self.product[2])
        self.price_input = QDoubleSpinBox()
        self.price_input.setMaximum(99999999999)
        self.price_input.setDecimals(2)
        self.price_input.setValue(self.product[3])
        
        layout.addRow("Product Name:", self.name_input)
        layout.addRow("Quantity:", self.qty_input)
        layout.addRow("Selling Price:", self.price_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)


class AddCustomerDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Add Customer")
        self.setGeometry(100, 100, 400, 200)
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.phone_input = QLineEdit()
        
        layout.addRow("Customer Name:", self.name_input)
        layout.addRow("Phone:", self.phone_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)


class EditCustomerDialog(QDialog):
    def __init__(self, parent, customer):
        super().__init__(parent)
        self.setWindowTitle("Edit Customer")
        self.setGeometry(100, 100, 400, 200)
        self.customer = customer
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setText(self.customer[1])
        self.phone_input = QLineEdit()
        self.phone_input.setText(self.customer[2] or "")
        
        layout.addRow("Customer Name:", self.name_input)
        layout.addRow("Phone:", self.phone_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)


class RecordSaleDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Record Sale")
        self.setGeometry(100, 100, 500, 350)
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout()
        
        self.product_combo = QComboBox()
        products = Product.all()
        for product in products:
            self.product_combo.addItem(product[1], product[0])
            
        self.customer_combo = QComboBox()
        customers = Customer.all()
        for customer in customers:
            self.customer_combo.addItem(customer[1], customer[0])
            
        self.qty_input = QSpinBox()
        self.qty_input.setMaximum(999999999)
        self.total_input = QDoubleSpinBox()
        self.total_input.setMaximum(99999999999)
        self.total_input.setDecimals(2)
        self.payment_input = QDoubleSpinBox()
        self.payment_input.setMaximum(99999999999)
        self.payment_input.setDecimals(2)
        
        layout.addRow("Product:", self.product_combo)
        layout.addRow("Customer:", self.customer_combo)
        layout.addRow("Quantity:", self.qty_input)
        layout.addRow("Total Amount:", self.total_input)
        layout.addRow("Payment Received:", self.payment_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)


class RecordPaymentDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Record Payment")
        self.setGeometry(100, 100, 400, 250)
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout()
        
        self.customer_combo = QComboBox()
        customers = Customer.all()
        for customer in customers:
            self.customer_combo.addItem(customer[1], customer[0])
            
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMaximum(99999999999)
        self.amount_input.setDecimals(2)
        
        layout.addRow("Customer:", self.customer_combo)
        layout.addRow("Amount:", self.amount_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)


# ============ TAB WIDGETS ============

class DashboardWidget(QWidget):
    """Dashboard showing key metrics and low-stock alerts"""
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        try:
            layout = QVBoxLayout()
            
            # Metrics row
            metrics_layout = QHBoxLayout()
            metrics_layout.addWidget(self.create_metric_box("📊 Total Products", "0", "#3498db"))
            metrics_layout.addWidget(self.create_metric_box("👥 Total Customers", "0", "#2ecc71"))
            metrics_layout.addWidget(self.create_metric_box("💰 Total Sales", "₦0.00", "#e74d3c7a"))
            metrics_layout.addWidget(self.create_metric_box("💵 Total Income", "₦0.00", "#bff312"))
            layout.addLayout(metrics_layout)
            
            # Low stock alerts
            layout.addWidget(QLabel("⚠️ LOW STOCK ALERTS"))
            self.low_stock_table = QTableWidget()
            self.low_stock_table.setColumnCount(4)
            self.low_stock_table.setHorizontalHeaderLabels(["Product ID", "Product Name", "Current Stock", "Selling Price"])
            self.low_stock_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            layout.addWidget(self.low_stock_table)
            
            # Debt alerts
            layout.addWidget(QLabel("❌ DEBT ALERTS"))
            self.debt_table = QTableWidget()
            self.debt_table.setColumnCount(5)
            self.debt_table.setHorizontalHeaderLabels(["Customer ID", "Customer Name", "Total Debt", "Phone", "Action"])
            self.debt_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            layout.addWidget(self.debt_table)
            
            # Income per stock
            layout.addWidget(QLabel("💰 INCOME PER STOCK"))
            self.income_table = QTableWidget()
            self.income_table.setColumnCount(3)
            self.income_table.setHorizontalHeaderLabels(["Product Name", "Total Revenue", "Units Sold"])
            self.income_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            layout.addWidget(self.income_table)
            
            self.setLayout(layout)
            self.refresh_data()
        except Exception as e:
            logger.error(f"Error initializing dashboard: {e}", exc_info=True)
            self.setLayout(QVBoxLayout())
        
    def create_metric_box(self, title, value, color):
        box = QFrame()
        box.setStyleSheet(f"background-color: {color}; border-radius: 8px; padding: 15px;")
        layout = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 11, QFont.Bold))
        title_label.setStyleSheet("color: white;")
        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 14, QFont.Bold))
        value_label.setStyleSheet("color: white;")
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        box.setLayout(layout)
        box.title_label = title_label
        box.value_label = value_label
        return box
        
    def refresh_data(self):
        """Refresh all dashboard data"""
        self.refresh_metrics()
        self.refresh_low_stock()
        self.refresh_debt()
        self.refresh_income_per_stock()
        
    def refresh_metrics(self):
        """Update metric boxes"""
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            cur.execute("SELECT COUNT(*) FROM products")
            product_count = cur.fetchone()[0]
            
            cur.execute("SELECT COUNT(*) FROM customers")
            customer_count = cur.fetchone()[0]
            
            cur.execute("SELECT SUM(total), SUM(payment) FROM sales")
            result = cur.fetchone()
            total_sales = result[0] or 0
            total_income = result[1] or 0
            
            conn.close()
            
            for child in self.findChildren(QFrame):
                if hasattr(child, 'title_label') and hasattr(child, 'value_label'):
                    if "Total Products" in child.title_label.text():
                        child.value_label.setText(str(product_count))
                    elif "Total Customers" in child.title_label.text():
                        child.value_label.setText(str(customer_count))
                    elif "Total Sales" in child.title_label.text():
                        child.value_label.setText(f"₦{total_sales:,.2f}")
                    elif "Total Income" in child.title_label.text():
                        child.value_label.setText(f"₦{total_income:,.2f}")
        except Exception as e:
            logger.error(f"Error refreshing metrics: {e}", exc_info=True)
                
    def refresh_low_stock(self):
        """Show products with low stock"""
        try:
            products = Product.all()
            self.low_stock_table.setRowCount(0)
            row_idx = 0
            for product in products:
                if product[2] < 10:
                    self.low_stock_table.insertRow(row_idx)
                    
                    item_id = QTableWidgetItem(str(product[0]))
                    item_id.setFlags(item_id.flags() & ~Qt.ItemIsEditable)
                    self.low_stock_table.setItem(row_idx, 0, item_id)
                    
                    item_name = QTableWidgetItem(product[1])
                    item_name.setFlags(item_name.flags() & ~Qt.ItemIsEditable)
                    self.low_stock_table.setItem(row_idx, 1, item_name)
                    
                    item_qty = QTableWidgetItem(str(product[2]))
                    item_qty.setFlags(item_qty.flags() & ~Qt.ItemIsEditable)
                    self.low_stock_table.setItem(row_idx, 2, item_qty)
                    
                    item_price = QTableWidgetItem(f"₦{product[3]:,.2f}")
                    item_price.setFlags(item_price.flags() & ~Qt.ItemIsEditable)
                    self.low_stock_table.setItem(row_idx, 3, item_price)
                    row_idx += 1
        except Exception as e:
            logger.error(f"Error refreshing low stock: {e}", exc_info=True)
                
    def refresh_debt(self):
        """Show customers with debt"""
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT customers.id, customers.name, SUM(sales.balance), customers.phone
                FROM customers
                LEFT JOIN sales ON customers.id = sales.customer_id
                GROUP BY customers.id
                HAVING SUM(sales.balance) > 0
            """)
            debts = cur.fetchall()
            conn.close()
            
            self.debt_table.setRowCount(0)
            for row_idx, debt in enumerate(debts):
                self.debt_table.insertRow(row_idx)
                
                item_id = QTableWidgetItem(str(debt[0]))
                item_id.setFlags(item_id.flags() & ~Qt.ItemIsEditable)
                self.debt_table.setItem(row_idx, 0, item_id)
                
                item_name = QTableWidgetItem(debt[1])
                item_name.setFlags(item_name.flags() & ~Qt.ItemIsEditable)
                self.debt_table.setItem(row_idx, 1, item_name)
                
                item_debt = QTableWidgetItem(f"₦{debt[2]:,.2f}")
                item_debt.setFlags(item_debt.flags() & ~Qt.ItemIsEditable)
                self.debt_table.setItem(row_idx, 2, item_debt)
                
                item_phone = QTableWidgetItem(debt[3] or "N/A")
                item_phone.setFlags(item_phone.flags() & ~Qt.ItemIsEditable)
                self.debt_table.setItem(row_idx, 3, item_phone)
                
                btn = QPushButton("Settle")
                btn.clicked.connect(lambda checked, c_id=debt[0], c_name=debt[1], amount=debt[2]: 
                                   self.settle_debt_quick(c_id, c_name, amount))
                self.debt_table.setCellWidget(row_idx, 4, btn)
        except Exception as e:
            logger.error(f"Error refreshing debt: {e}", exc_info=True)
    
    def settle_debt_quick(self, customer_id, customer_name, debt_amount):
        """Quick debt settlement from dashboard"""
        dialog = DebtSettlementDialog(self, customer_name, debt_amount)
        if dialog.exec_():
            payment_amount = dialog.amount_input.value()
            if payment_amount > 0:
                Payment.record(customer_id, payment_amount)
                QMessageBox.information(self, "Success", f"Payment of ₦{payment_amount:,.2f} recorded")
                self.refresh_data()
            
    def refresh_income_per_stock(self):
        """Show income and units per product"""
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT products.name, SUM(sales.payment), SUM(sales.quantity)
                FROM products
                LEFT JOIN sales ON products.id = sales.product_id
                GROUP BY products.id
            """)
            income_data = cur.fetchall()
            conn.close()
            
            self.income_table.setRowCount(0)
            for row_idx, data in enumerate(income_data):
                self.income_table.insertRow(row_idx)
                
                item_name = QTableWidgetItem(data[0] or "Unknown")
                item_name.setFlags(item_name.flags() & ~Qt.ItemIsEditable)
                self.income_table.setItem(row_idx, 0, item_name)
                
                item_revenue = QTableWidgetItem(f"₦{data[1] or 0:,.2f}")
                item_revenue.setFlags(item_revenue.flags() & ~Qt.ItemIsEditable)
                self.income_table.setItem(row_idx, 1, item_revenue)
                
                item_units = QTableWidgetItem(str(data[2] or 0))
                item_units.setFlags(item_units.flags() & ~Qt.ItemIsEditable)
                self.income_table.setItem(row_idx, 2, item_units)
        except Exception as e:
            logger.error(f"Error refreshing income per stock: {e}", exc_info=True)


class ProductsTab(QWidget):
    """Products management tab"""
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        btn_layout = QHBoxLayout()
        btn_add = QPushButton("➕ Add Product")
        btn_add.clicked.connect(self.add_product)
        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.clicked.connect(self.refresh_table)
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_refresh)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Product Name", "Quantity", "Selling Price", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setSelectionMode(self.table.SingleSelection)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.refresh_table()
        
    def refresh_table(self):
        try:
            products = Product.all()
            self.table.setRowCount(len(products))
            for row, product in enumerate(products):
                item_id = QTableWidgetItem(str(product[0]))
                item_id.setFlags(item_id.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 0, item_id)
                
                item_name = QTableWidgetItem(product[1])
                item_name.setFlags(item_name.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 1, item_name)
                
                item_qty = QTableWidgetItem(str(product[2]))
                item_qty.setFlags(item_qty.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 2, item_qty)
                
                item_price = QTableWidgetItem(f"₦{product[3]:,.2f}")
                item_price.setFlags(item_price.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 3, item_price)
                
                btn = QPushButton("Edit")
                btn.clicked.connect(lambda checked, p_id=product[0]: self.edit_product(p_id))
                self.table.setCellWidget(row, 4, btn)
        except Exception as e:
            logger.error(f"Error refreshing products: {e}", exc_info=True)
            
    def add_product(self):
        dialog = AddProductDialog(self)
        if dialog.exec_():
            Product.add(dialog.name_input.text(), dialog.qty_input.value(), dialog.price_input.value())
            self.refresh_table()
            
    def edit_product(self, product_id):
        products = Product.all()
        product = next((p for p in products if p[0] == product_id), None)
        if product:
            dialog = EditProductDialog(self, product)
            if dialog.exec_():
                Product.update(product_id, dialog.name_input.text(), 
                             dialog.qty_input.value(), dialog.price_input.value())
                self.refresh_table()


class CustomersTab(QWidget):
    """Customers management tab"""
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        btn_layout = QHBoxLayout()
        btn_add = QPushButton("➕ Add Customer")
        btn_add.clicked.connect(self.add_customer)
        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.clicked.connect(self.refresh_table)
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_refresh)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Phone", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setSelectionMode(self.table.SingleSelection)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.refresh_table()
        
    def refresh_table(self):
        try:
            customers = Customer.all()
            self.table.setRowCount(len(customers))
            for row, customer in enumerate(customers):
                item_id = QTableWidgetItem(str(customer[0]))
                item_id.setFlags(item_id.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 0, item_id)
                
                item_name = QTableWidgetItem(customer[1])
                item_name.setFlags(item_name.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 1, item_name)
                
                item_phone = QTableWidgetItem(customer[2] or "N/A")
                item_phone.setFlags(item_phone.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 2, item_phone)
                
                btn = QPushButton("Edit")
                btn.clicked.connect(lambda checked, c_id=customer[0]: self.edit_customer(c_id))
                self.table.setCellWidget(row, 3, btn)
        except Exception as e:
            logger.error(f"Error refreshing customers: {e}", exc_info=True)
            
    def add_customer(self):
        dialog = AddCustomerDialog(self)
        if dialog.exec_():
            Customer.add(dialog.name_input.text(), dialog.phone_input.text())
            self.refresh_table()
            
    def edit_customer(self, customer_id):
        customers = Customer.all()
        customer = next((c for c in customers if c[0] == customer_id), None)
        if customer:
            dialog = EditCustomerDialog(self, customer)
            if dialog.exec_():
                Customer.update(customer_id, dialog.name_input.text(), dialog.phone_input.text())
                self.refresh_table()


class SalesTab(QWidget):
    """Sales management tab"""
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        btn_layout = QHBoxLayout()
        btn_record = QPushButton("📝 Record Sale")
        btn_record.clicked.connect(self.record_sale)
        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.clicked.connect(self.refresh_table)
        btn_layout.addWidget(btn_record)
        btn_layout.addWidget(btn_refresh)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels(["ID", "Product", "Customer", "Qty", "Total", "Paid", "Balance", "Date", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setSelectionMode(self.table.SingleSelection)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.refresh_table()
        
    def refresh_table(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT sales.id, products.name, customers.name, sales.quantity, 
                       sales.total, sales.payment, sales.balance, sales.date, 
                       sales.customer_id
                FROM sales
                LEFT JOIN products ON sales.product_id = products.id
                LEFT JOIN customers ON sales.customer_id = customers.id
                ORDER BY sales.id DESC
            """)
            sales = cur.fetchall()
            conn.close()
            
            self.table.setRowCount(len(sales))
            for row, sale in enumerate(sales):
                item_id = QTableWidgetItem(str(sale[0]))
                item_id.setFlags(item_id.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 0, item_id)
                
                item_product = QTableWidgetItem(sale[1] or "Unknown")
                item_product.setFlags(item_product.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 1, item_product)
                
                item_customer = QTableWidgetItem(sale[2] or "Unknown")
                item_customer.setFlags(item_customer.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 2, item_customer)
                
                item_qty = QTableWidgetItem(str(sale[3]))
                item_qty.setFlags(item_qty.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 3, item_qty)
                
                item_total = QTableWidgetItem(f"₦{sale[4]:,.2f}")
                item_total.setFlags(item_total.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 4, item_total)
                
                item_paid = QTableWidgetItem(f"₦{sale[5]:,.2f}")
                item_paid.setFlags(item_paid.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 5, item_paid)
                
                item_balance = QTableWidgetItem(f"₦{sale[6]:,.2f}")
                item_balance.setFlags(item_balance.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 6, item_balance)
                
                item_date = QTableWidgetItem(sale[7][:10] if sale[7] else "N/A")
                item_date.setFlags(item_date.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 7, item_date)
                
                btn_container = QWidget()
                btn_layout = QHBoxLayout()
                btn_layout.setContentsMargins(0, 0, 0, 0)
                
                btn_payment = QPushButton("💳")
                btn_payment.setMaximumWidth(35)
                btn_payment.clicked.connect(lambda checked, s_id=sale[0], c_id=sale[8], balance=sale[6]: 
                                          self.add_payment(s_id, c_id, balance))
                
                btn_layout.addWidget(btn_payment)
                btn_layout.addStretch()
                btn_container.setLayout(btn_layout)
                self.table.setCellWidget(row, 8, btn_container)
        except Exception as e:
            logger.error(f"Error refreshing sales: {e}", exc_info=True)
            
    def add_payment(self, sale_id, customer_id, current_balance):
        """Add partial payment to a sale"""
        dialog = PartialPaymentDialog(self, sale_id, customer_id, current_balance)
        if dialog.exec_():
            amount = dialog.amount_input.value()
            if amount > 0:
                conn = get_connection()
                cur = conn.cursor()
                
                new_balance = current_balance - amount
                cur.execute("UPDATE sales SET balance=? WHERE id=?", (new_balance, sale_id))
                
                Payment.record(customer_id, amount)
                
                conn.commit()
                conn.close()
                
                QMessageBox.information(self, "Success", f"Payment of ₦{amount:,.2f} recorded")
                self.refresh_table()
            
    def record_sale(self):
        dialog = RecordSaleDialog(self)
        if dialog.exec_():
            product_id = dialog.product_combo.currentData()
            customer_id = dialog.customer_combo.currentData()
            quantity = dialog.qty_input.value()
            total = dialog.total_input.value()
            payment = dialog.payment_input.value()
            balance = total - payment
            
            product_name = dialog.product_combo.currentText()
            customer_name = dialog.customer_combo.currentText()
            
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT quantity FROM products WHERE id=?", (product_id,))
            current_qty = cur.fetchone()[0]
            cur.execute("UPDATE products SET quantity=? WHERE id=?", (current_qty - quantity, product_id))
            conn.commit()
            conn.close()
            
            Sale.record(product_id, customer_id, quantity, total, payment, balance, 
                       customer_name, product_name)
            self.refresh_table()


class PaymentsTab(QWidget):
    """Payments management tab"""
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        btn_layout = QHBoxLayout()
        btn_record = QPushButton("💳 Record Payment")
        btn_record.clicked.connect(self.record_payment)
        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.clicked.connect(self.refresh_tables)
        btn_layout.addWidget(btn_record)
        btn_layout.addWidget(btn_refresh)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        debt_label = QLabel("❌ DEBT SETTLEMENT")
        debt_label.setFont(QFont("Arial", 11, QFont.Bold))
        layout.addWidget(debt_label)
        
        self.debt_table = QTableWidget()
        self.debt_table.setColumnCount(5)
        self.debt_table.setHorizontalHeaderLabels(["Customer", "Total Debt", "Phone", "Status", "Action"])
        self.debt_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.debt_table.setMaximumHeight(150)
        layout.addWidget(self.debt_table)
        
        payment_label = QLabel("✅ RECENT PAYMENTS")
        payment_label.setFont(QFont("Arial", 11, QFont.Bold))
        layout.addWidget(payment_label)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Customer", "Amount", "Date"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.refresh_tables()
        
    def refresh_tables(self):
        self.refresh_debt_table()
        self.refresh_payment_table()
    
    def refresh_debt_table(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT customers.id, customers.name, SUM(sales.balance), customers.phone
                FROM customers
                LEFT JOIN sales ON customers.id = sales.customer_id
                GROUP BY customers.id
                HAVING SUM(sales.balance) > 0
                ORDER BY SUM(sales.balance) DESC
            """)
            debts = cur.fetchall()
            conn.close()
            
            self.debt_table.setRowCount(len(debts))
            for row, debt in enumerate(debts):
                item_name = QTableWidgetItem(debt[1])
                item_name.setFlags(item_name.flags() & ~Qt.ItemIsEditable)
                self.debt_table.setItem(row, 0, item_name)
                
                item_debt = QTableWidgetItem(f"₦{debt[2]:,.2f}")
                item_debt.setFlags(item_debt.flags() & ~Qt.ItemIsEditable)
                self.debt_table.setItem(row, 1, item_debt)
                
                item_phone = QTableWidgetItem(debt[3] or "N/A")
                item_phone.setFlags(item_phone.flags() & ~Qt.ItemIsEditable)
                self.debt_table.setItem(row, 2, item_phone)
                
                status_label = "OVERDUE" if debt[2] > 0 else "SETTLED"
                status_item = QTableWidgetItem(status_label)
                status_item.setFlags(status_item.flags() & ~Qt.ItemIsEditable)
                self.debt_table.setItem(row, 3, status_item)
                
                btn = QPushButton("Settle 🔔")
                btn.clicked.connect(lambda checked, c_id=debt[0], c_name=debt[1], amount=debt[2]: 
                                   self.settle_debt(c_id, c_name, amount))
                self.debt_table.setCellWidget(row, 4, btn)
        except Exception as e:
            logger.error(f"Error refreshing debt table: {e}", exc_info=True)
    
    def refresh_payment_table(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT payments.id, customers.name, payments.amount, payments.date
                FROM payments
                LEFT JOIN customers ON payments.customer_id = customers.id
                ORDER BY payments.id DESC LIMIT 20
            """)
            payments = cur.fetchall()
            conn.close()
            
            self.table.setRowCount(len(payments))
            for row, payment in enumerate(payments):
                item_id = QTableWidgetItem(str(payment[0]))
                item_id.setFlags(item_id.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 0, item_id)
                
                item_customer = QTableWidgetItem(payment[1] or "Unknown")
                item_customer.setFlags(item_customer.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 1, item_customer)
                
                item_amount = QTableWidgetItem(f"₦{payment[2]:,.2f}")
                item_amount.setFlags(item_amount.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 2, item_amount)
                
                item_date = QTableWidgetItem(payment[3][:10] if payment[3] else "N/A")
                item_date.setFlags(item_date.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 3, item_date)
        except Exception as e:
            logger.error(f"Error refreshing payment table: {e}", exc_info=True)
    
    def settle_debt(self, customer_id, customer_name, debt_amount):
        """Quick settle debt button"""
        dialog = DebtSettlementDialog(self, customer_name, debt_amount)
        if dialog.exec_():
            payment_amount = dialog.amount_input.value()
            if payment_amount > 0:
                Payment.record(customer_id, payment_amount)
                QMessageBox.information(self, "Success", f"Payment of ₦{payment_amount:,.2f} recorded for {customer_name}")
                self.refresh_tables()
            
    def record_payment(self):
        dialog = RecordPaymentDialog(self)
        if dialog.exec_():
            customer_id = dialog.customer_combo.currentData()
            amount = dialog.amount_input.value()
            Payment.record(customer_id, amount)
            self.refresh_tables()


class AuditTab(QWidget):
    """Audit log tab"""
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        btn_layout = QHBoxLayout()
        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.clicked.connect(self.refresh_table)
        btn_export = QPushButton("📊 Export CSV")
        btn_export.clicked.connect(self.export_csv)
        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_export)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Username", "Action", "Details", "Timestamp"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.refresh_table()
        
    def refresh_table(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, username, action, details, created_at FROM audit ORDER BY created_at DESC")
            logs = cur.fetchall()
            conn.close()
            
            self.table.setRowCount(len(logs))
            for row, log in enumerate(logs):
                item_user = QTableWidgetItem(log[1])
                item_user.setFlags(item_user.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 0, item_user)
                
                item_action = QTableWidgetItem(log[2])
                item_action.setFlags(item_action.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 1, item_action)
                
                item_details = QTableWidgetItem(log[3])
                item_details.setFlags(item_details.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 2, item_details)
                
                item_time = QTableWidgetItem(log[4][:19] if log[4] else "N/A")
                item_time.setFlags(item_time.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, 3, item_time)
        except Exception as e:
            logger.error(f"Error refreshing audit: {e}", exc_info=True)
            
    def export_csv(self):
        from utils.path_manager import BACKUPS_DIR
        filename = BACKUPS_DIR / f"audit_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        export_audit_csv(str(filename))
        QMessageBox.information(self, "Success", f"Audit log exported to {filename}")


class MainWindow(QMainWindow):
    """Main application window with tabbed interface"""
    
    def __init__(self, role="user"):
        super().__init__()
        self.role = role
        self.setWindowTitle(f"CMS Stock Manager - {role.upper()}")
        self.setGeometry(100, 100, 1400, 800)
        
        self.tabs = QTabWidget()
        self.dashboard = DashboardWidget()
        self.products_tab = ProductsTab()
        self.customers_tab = CustomersTab()
        self.sales_tab = SalesTab()
        self.payments_tab = PaymentsTab()
        self.audit_tab = AuditTab()
        
        self.tabs.addTab(self.dashboard, "📊 Dashboard")
        self.tabs.addTab(self.products_tab, "📦 Products")
        self.tabs.addTab(self.customers_tab, "👥 Customers")
        self.tabs.addTab(self.sales_tab, "🛒 Sales")
        self.tabs.addTab(self.payments_tab, "💳 Payments")
        self.tabs.addTab(self.audit_tab, "📋 Audit Log")
        
        self.setCentralWidget(self.tabs)
        
        font = QFont("Arial", 10)
        self.setFont(font)
        
    def refresh_all(self):
        """Refresh all tabs"""
        self.dashboard.refresh_data()
        self.products_tab.refresh_table()
        self.customers_tab.refresh_table()
        self.sales_tab.refresh_table()
        self.payments_tab.refresh_tables()
        self.audit_tab.refresh_table()
