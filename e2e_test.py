from models.product import Product
from models.customer import Customer
from models.sale import Sale
from models.payment import Payment
from utils.audit import export_audit_csv
from pathlib import Path

# ensure at least one product and customer exist
if not Product.all():
    Product.add('TEST-PROD', 10, 100.0)
if not Customer.all():
    Customer.add('TEST-CUST','000')
prod = Product.all()[0]
cust = Customer.all()[0]
print('Using', prod, cust)
# record a sale and a payment to trigger audit and backup
sale_id, receipt = Sale.record(prod[0], cust[0], 1, prod[3], payment=50, balance=prod[3]-50, customer_name=cust[1], product_name=prod[1])
print('Sale recorded:', sale_id, receipt)
payment_id = Payment.record(cust[0], 25)
print('Payment recorded:', payment_id)
# export audit
csv_path = export_audit_csv('backups/audit_test_export.csv')
print('Exported CSV:', csv_path)
# show recent backups
bk = Path('backups')
if bk.exists():
    items = sorted(bk.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)
    print('Backups:')
    for i in items[:5]:
        print(' -', i)
else:
    print('No backups found')
