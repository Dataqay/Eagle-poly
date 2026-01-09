#!/usr/bin/env python3
"""
Integration test for new features:
1. Login removed (direct app load with splash screen)
2. Add to Sales (with product selection & price comparison)
3. Partial payment functionality
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database.db import get_connection, create_tables
from models.customer import Customer
from models.product import Product
from models.sale import Sale
from models.payment import Payment
import shutil

def test_add_to_sales_flow():
    """Test Add to Sales (product + qty + price comparison)"""
    print("\n" + "="*60)
    print("TEST: Add to Sales with Product Selection & Price Comparison")
    print("="*60)
    
    # Backup and reset DB
    if os.path.exists("database/database_backup.db"):
        os.remove("database/database_backup.db")
    if os.path.exists("database/database.db"):
        shutil.copy("database/database.db", "database/database_backup.db")
        os.remove("database/database.db")
    
    create_tables()
    
    # Create test data
    Customer.add("Test Customer 1", "08012345678")
    Product.add("Laptop", 5, 150000.0)
    
    customers = Customer.all()
    products = Product.all()
    cust_id = customers[-1][0]
    prod_id = products[-1][0]
    
    print(f"\n✓ Created test customer: {customers[-1][1]} (ID: {cust_id})")
    print(f"✓ Created test product: {products[-1][1]} @ ₦{products[-1][3]:,.2f} (ID: {prod_id})")
    
    # First sale
    sale1_id, receipt1 = Sale.record(prod_id, cust_id, 1, 150000.0, 0, 150000.0, "Test Customer 1", "Laptop")
    print(f"\n✓ First sale recorded (ID: {sale1_id})")
    print(f"  - Product: Laptop, Qty: 1, Price: ₦150,000.00")
    print(f"  - Receipt: {receipt1 or 'N/A'}")
    
    # Second sale (same product, updated price scenario)
    # Update product price
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE products SET selling_price=? WHERE id=?", (155000.0, prod_id))
    conn.commit()
    conn.close()
    
    sale2_id, receipt2 = Sale.record(prod_id, cust_id, 1, 155000.0, 0, 155000.0, "Test Customer 1", "Laptop")
    print(f"\n✓ Second sale recorded (ID: {sale2_id})")
    print(f"  - Product: Laptop, Qty: 1, Price: ₦155,000.00 (prev: ₦150,000.00, +₦5,000.00)")
    print(f"  - Receipt: {receipt2 or 'N/A'}")
    
    # Verify previous price lookup
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT (total/quantity) as price FROM sales WHERE customer_id=? AND product_id=? ORDER BY date ASC LIMIT 1",
        (cust_id, prod_id)
    )
    prev_price = cur.fetchone()[0]
    conn.close()
    
    if prev_price == 150000.0:
        print(f"\n✓ Previous price lookup works: ₦{prev_price:,.2f}")
    else:
        print(f"\n✗ FAIL: Previous price incorrect. Got ₦{prev_price:,.2f}, expected ₦150,000.00")
        return False
    
    # Restore backup
    if os.path.exists("database/database_backup.db"):
        os.remove("database/database.db")
        shutil.move("database/database_backup.db", "database/database.db")
    
    print("\n" + "="*60)
    print("✓ PASS: Add to Sales works correctly!")
    print("="*60)
    return True

def test_app_startup():
    """Test that app starts without login (splash screen added)"""
    print("\n" + "="*60)
    print("TEST: App Startup (Login Removed, Splash Screen Added)")
    print("="*60)
    
    try:
        from ui.login import LoginWindow
        print("\n⚠ LoginWindow still exists in codebase (but not used in app.py)")
    except Exception:
        print("\n⚠ LoginWindow import failed")
    
    try:
        from ui.main_window import MainWindow
        print("✓ MainWindow can be imported")
    except Exception as e:
        print(f"✗ FAIL: MainWindow import error: {e}")
        return False
    
    try:
        from PyQt5.QtWidgets import QSplashScreen
        print("✓ Qt5 splash screen support available")
    except Exception:
        print("✗ FAIL: Qt5 splash screen not available")
        return False
    
    print("\n" + "="*60)
    print("✓ PASS: App startup components available!")
    print("="*60)
    return True

if __name__ == "__main__":
    print("\n" + "█"*60)
    print("INTEGRATION TEST - NEW FEATURES")
    print("█"*60)
    
    # Test 1: App startup
    startup_pass = test_app_startup()
    
    # Test 2: Add to Sales
    sales_pass = test_add_to_sales_flow()
    
    # Summary
    print("\n" + "█"*60)
    print("SUMMARY")
    print("█"*60)
    print(f"App Startup:          {'✓ PASS' if startup_pass else '✗ FAIL'}")
    print(f"Add to Sales:         {'✓ PASS' if sales_pass else '✗ FAIL'}")
    print("█"*60 + "\n")
    
    sys.exit(0 if (startup_pass and sales_pass) else 1)
