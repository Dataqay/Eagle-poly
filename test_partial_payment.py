"""Test partial payment allocation across multiple sales for a customer."""
from models.product import Product
from models.customer import Customer
from models.sale import Sale
from models.payment import Payment
from database.db import get_connection
from datetime import datetime

print("=" * 70)
print("TEST: Partial Payment Allocation (FIFO)")
print("=" * 70)

# Ensure test data exists
products = Product.all()
if not products:
    Product.add('TEST-PROD', 100, 50000.0)
    products = Product.all()

customers = Customer.all()
if not customers:
    Customer.add('TEST-CUST-PARTIAL', '555-0001')
    customers = Customer.all()

product = products[0]
customer = customers[0]

print(f"\n✓ Using product: {product[1]} (₦{product[3]})")
print(f"✓ Using customer: {customer[1]}")

# Create 3 sales with outstanding balances
print("\n--- Creating 3 Sales (each with partial payment) ---")
sales = []
for i in range(3):
    qty = 1
    total = product[3] * qty
    payment = total * 0.3  # 30% paid upfront
    balance = total - payment
    sale_id, _ = Sale.record(product[0], customer[0], qty, total, payment, balance, customer[1], product[1])
    sales.append((sale_id, total, balance))
    print(f"Sale {i+1}: ID={sale_id}, Total=₦{total:,.0f}, Paid=₦{payment:,.0f}, Balance=₦{balance:,.0f}")

# Check initial outstanding balance
conn = get_connection()
cur = conn.cursor()
cur.execute("SELECT SUM(balance) FROM sales WHERE customer_id=?", (customer[0],))
total_outstanding = cur.fetchone()[0] or 0
conn.close()
print(f"\n✓ Total outstanding before payment: ₦{total_outstanding:,.2f}")

# Now make a partial payment that covers sale 1 + part of sale 2
partial_payment_amount = sales[0][2] + (sales[1][2] * 0.5)  # Full sale 1 + half of sale 2
print(f"\n--- Recording Partial Payment ---")
print(f"Payment amount: ₦{partial_payment_amount:,.2f}")
print(f"(Should clear sale 1 and reduce sale 2 by half)")

payment_id, allocations = Payment.apply_payment_to_customer(customer[0], partial_payment_amount)

print(f"\n✓ Payment ID: {payment_id}")
print(f"✓ Allocations:")
for sale_id, applied_amount in allocations:
    print(f"  - Sale {sale_id}: ₦{applied_amount:,.2f}")

# Check sales after payment
print(f"\n--- Sales Status After Partial Payment ---")
conn = get_connection()
cur = conn.cursor()
cur.execute("SELECT id, total, payment, balance FROM sales WHERE customer_id=? ORDER BY date ASC", (customer[0],))
updated_sales = cur.fetchall()
cur.execute("SELECT SUM(balance) FROM sales WHERE customer_id=?", (customer[0],))
new_outstanding = cur.fetchone()[0] or 0
conn.close()

for sale in updated_sales:
    sale_id, total, paid, balance = sale
    print(f"Sale {sale_id}: Total=₦{total:,.0f}, Paid=₦{paid:,.0f}, Balance=₦{balance:,.0f}")

print(f"\n✓ Total outstanding after payment: ₦{new_outstanding:,.2f}")
print(f"✓ Amount cleared: ₦{total_outstanding - new_outstanding:,.2f}")

# Validate
expected_remaining = total_outstanding - partial_payment_amount
if abs(new_outstanding - expected_remaining) < 0.01:
    print(f"\n✅ PASS: Partial payment correctly allocated!")
    print(f"   Expected remaining: ₦{expected_remaining:,.2f}")
    print(f"   Actual remaining:   ₦{new_outstanding:,.2f}")
else:
    print(f"\n❌ FAIL: Balance mismatch!")
    print(f"   Expected remaining: ₦{expected_remaining:,.2f}")
    print(f"   Actual remaining:   ₦{new_outstanding:,.2f}")

print("\n" + "=" * 70)
