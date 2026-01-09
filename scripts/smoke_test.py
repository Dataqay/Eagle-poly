"""
Smoke test to create sample data and exercise add/edit/delete/payment flows.
Run with: python -m scripts.smoke_test
"""
from models.product import Product
from models.customer import Customer
from models.sale import Sale
from models.payment import Payment
from database.db import get_connection

print('Running smoke test...')

# Cleanup existing sample entries (best-effort)
conn = get_connection()
cur = conn.cursor()
cur.execute("DELETE FROM products WHERE name LIKE 'TEST_%'")
cur.execute("DELETE FROM customers WHERE name LIKE 'TEST_%'")
cur.execute("DELETE FROM sales WHERE date LIKE 'TEST_%' OR id<0")
conn.commit()
conn.close()

# Create product and customer
Product.add('TEST_Product1', 10, 250.0)
Customer.add('TEST_Customer1', '0800000000')

products = Product.all()
customers = Customer.all()
print('Products:', products[-3:])
print('Customers:', customers[-3:])

prod = products[-1]
cust = customers[-1]

# Record sale with partial payment
total = prod[3] * 2
sale_id, receipt = Sale.record(prod[0], cust[0], 2, total, payment=100.0, balance=total-100.0, customer_name=cust[1], product_name=prod[1])
print('Recorded sale for', prod[1], 'sale_id=', sale_id, 'receipt=', receipt)

# Apply extra payment using Sale.update_payment
# Find last sale id
conn = get_connection()
cur = conn.cursor()
cur.execute('SELECT id FROM sales ORDER BY date DESC LIMIT 1')
row = cur.fetchone()
if row:
    sale_id = row[0]
    print('Applying extra payment of 50.0 to sale', sale_id)
    ok = Sale.update_payment(sale_id, 50.0)
    print('Payment applied:', ok)
else:
    print('No sale found to update')

print('Smoke test complete')
