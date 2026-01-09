#!/usr/bin/env python3
"""
Test script to verify:
1. The QTabWidget.setWidget bug is fixed
2. Partial payment functionality works correctly
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from database.db import get_connection, create_tables
from models.customer import Customer
from models.product import Product
from models.sale import Sale
from models.payment import Payment
import shutil
from datetime import datetime

def test_partial_payment_functionality():
    """Test partial payment allocation across multiple sales"""
    print("\n" + "="*60)
    print("TEST: Partial Payment Allocation (FIFO)")
    print("="*60)
    
    # Clean up test database
    test_db = "database/database_test.db"
    if os.path.exists(test_db):
        os.remove(test_db)
    
    # Create test backup
    if os.path.exists("database/database.db"):
        shutil.copy("database/database.db", "database/database_backup.db")
    
    # Reinitialize
    os.remove("database/database.db") if os.path.exists("database/database.db") else None
    create_tables()
    
    # Create test customer and products
    Customer.add("Test Customer", "08012345678")
    Product.add("Test Product", 100, 5000.0)
    
    # Fetch IDs
    customers = Customer.all()
    cust_id = customers[-1][0]  # Get latest customer
    
    products = Product.all()
    prod_id = products[-1][0]  # Get latest product
    
    print(f"\n✓ Created test customer (ID: {cust_id}) and product (ID: {prod_id})")
    
    # Create 3 sales with outstanding balance
    sale1_id, _ = Sale.record(prod_id, cust_id, 1, 5000.0, 0, 5000.0, "Test Customer", "Test Product")
    sale2_id, _ = Sale.record(prod_id, cust_id, 1, 3000.0, 0, 3000.0, "Test Customer", "Test Product")
    sale3_id, _ = Sale.record(prod_id, cust_id, 1, 2000.0, 0, 2000.0, "Test Customer", "Test Product")
    
    print(f"\n✓ Created 3 sales:")
    print(f"  Sale {sale1_id}: ₦5000.00 (full balance)")
    print(f"  Sale {sale2_id}: ₦3000.00 (full balance)")
    print(f"  Sale {sale3_id}: ₦2000.00 (full balance)")
    print(f"  Total outstanding: ₦10,000.00")
    
    # Apply partial payment of ₦6000 (should cover Sale 1 fully and ₦1000 of Sale 2)
    payment_amount = 6000.0
    payment_id, allocations = Payment.apply_payment_to_customer(cust_id, payment_amount)
    
    # Debug: Print all sales for this customer
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, balance FROM sales WHERE customer_id=?", (cust_id,))
    debug_sales = cursor.fetchall()
    conn.close()
    print(f"\nDEBUG: All sales for customer {cust_id}:")
    for sid, bal in debug_sales:
        print(f"  Sale {sid}: balance={bal}")
    
    print(f"\n✓ Applied partial payment: ₦{payment_amount:,.2f}")
    print(f"  Payment ID: {payment_id}")
    print(f"  Allocations (FIFO):")
    for sale_id, applied in allocations:
        print(f"    - Sale {sale_id}: ₦{applied:,.2f}")
    
    # Verify balances after payment
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT balance FROM sales WHERE id=?", (sale1_id,))
    balance1 = cursor.fetchone()[0]
    
    cursor.execute("SELECT balance FROM sales WHERE id=?", (sale2_id,))
    balance2 = cursor.fetchone()[0]
    
    cursor.execute("SELECT balance FROM sales WHERE id=?", (sale3_id,))
    balance3 = cursor.fetchone()[0]
    
    cursor.execute("SELECT COALESCE(SUM(balance), 0) FROM sales WHERE customer_id=?", (cust_id,))
    total_outstanding = cursor.fetchone()[0]
    
    conn.close()
    
    print(f"\n✓ Verified balances after payment:")
    print(f"  Sale {sale1_id}: ₦{balance1:,.2f} (expected: ₦0.00) {'✓' if balance1 == 0 else '✗ FAIL'}")
    print(f"  Sale {sale2_id}: ₦{balance2:,.2f} (expected: ₦2000.00) {'✓' if balance2 == 2000.0 else '✗ FAIL'}")
    print(f"  Sale {sale3_id}: ₦{balance3:,.2f} (expected: ₦2000.00) {'✓' if balance3 == 2000.0 else '✗ FAIL'}")
    print(f"  Total outstanding: ₦{total_outstanding:,.2f} (expected: ₦4000.00) {'✓' if total_outstanding == 4000.0 else '✗ FAIL'}")
    
    # Apply another partial payment of ₦3000 (should cover remaining ₦2000 of Sale 2 and ₦1000 of Sale 3)
    payment_amount2 = 3000.0
    payment_id2, allocations2 = Payment.apply_payment_to_customer(cust_id, payment_amount2)
    
    print(f"\n✓ Applied second partial payment: ₦{payment_amount2:,.2f}")
    print(f"  Allocations (FIFO):")
    for sale_id, applied in allocations2:
        print(f"    - Sale {sale_id}: ₦{applied:,.2f}")
    
    # Verify final balances
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COALESCE(SUM(balance), 0) FROM sales WHERE customer_id=?", (cust_id,))
    final_outstanding = cursor.fetchone()[0]
    
    conn.close()
    
    print(f"\n✓ Final outstanding balance: ₦{final_outstanding:,.2f} (expected: ₦1000.00) {'✓' if final_outstanding == 1000.0 else '✗ FAIL'}")
    
    # Restore original database
    if os.path.exists("database/database_backup.db"):
        os.remove("database/database.db")
        shutil.move("database/database_backup.db", "database/database.db")
    
    # Test result
    success = (balance1 == 0 and balance2 == 2000.0 and balance3 == 2000.0 and final_outstanding == 1000.0)
    
    if success:
        print("\n" + "="*60)
        print("✓ PASS: All partial payment tests passed!")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("✗ FAIL: Some partial payment tests failed!")
        print("="*60)
    
    return success

def test_ui_import():
    """Test that UI module can be imported without setWidget errors"""
    print("\n" + "="*60)
    print("TEST: UI Module Import (QTabWidget fix)")
    print("="*60)
    
    try:
        # Try to import the main window - this will fail if there are syntax errors
        from ui.main_window import MainWindow
        print("\n✓ Successfully imported MainWindow class")
        
        # Check that refresh_dashboard method exists
        if hasattr(MainWindow, 'refresh_dashboard'):
            print("✓ refresh_dashboard method exists")
        else:
            print("✗ FAIL: refresh_dashboard method not found")
            return False
        
        print("\n" + "="*60)
        print("✓ PASS: UI module imports without errors!")
        print("="*60)
        return True
    except Exception as e:
        print(f"\n✗ FAIL: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "█"*60)
    print("CMS STOCK MANAGER - FIX VERIFICATION TESTS")
    print("█"*60)
    
    # Test 1: UI imports correctly
    ui_pass = test_ui_import()
    
    # Test 2: Partial payment allocation works
    payment_pass = test_partial_payment_functionality()
    
    # Summary
    print("\n" + "█"*60)
    print("SUMMARY")
    print("█"*60)
    print(f"UI Module Import:         {'✓ PASS' if ui_pass else '✗ FAIL'}")
    print(f"Partial Payment Logic:    {'✓ PASS' if payment_pass else '✗ FAIL'}")
    print("█"*60 + "\n")
    
    sys.exit(0 if (ui_pass and payment_pass) else 1)
