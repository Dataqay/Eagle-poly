# CMS Stock Manager - Complete Features Guide

## 📋 Overview
This guide documents all features of the CMS Stock Manager, including the newly added **Search Functionality** and **Debt Settlement** features.

---

## 🔍 NEW: Search Functionality

### Available in All Main Tabs
Every data table now has a **real-time search bar** to quickly find records without scrolling through large lists.

### How to Search

#### 1. **Products Tab**
- **Search by:** Product Name
- Type in the search box to instantly filter products
- Helpful when you have many products in inventory

**Example:** Search "dell" to find all Dell products

#### 2. **Customers Tab**
- **Search by:** Customer Name or Phone Number
- Filter customers instantly as you type
- Useful for large customer databases

**Example:** Search "ade" or "0815" to find customer "ade"

#### 3. **Sales & Payments Tab**
- **Search by:** Customer Name or Product Name
- Find sales quickly by customer or product
- See all transactions related to a search term

**Example:** Search "laptop" to see all laptop sales

#### 4. **Payments History Tab**
- **Search by:** Customer Name
- Quickly locate payment records
- Track all payments from a specific customer

**Example:** Search "john" to see all payments from John

---

## ✅ NEW: Settle Debt Feature

### What is Debt Settlement?
When a customer has an **outstanding balance** (money they owe), you can now **settle/cancel that debt** with one click.

### When to Use Settle Debt
1. **Customer has paid in full** - Records the remaining balance as a payment
2. **Debt write-off** - Mark a debt as settled (bad debt)
3. **Adjusted invoice** - Correct a balance error

### How to Settle Debt

#### Step 1: Go to "Sales & Payments" Tab
- This tab shows all sales records
- You'll see columns for: Customer, Product, Total, Paid, **Balance**

#### Step 2: Find the Sale with Outstanding Balance
- Look for a sale where **Balance (₦) > 0**
- Use the search bar to quickly find the customer's name

#### Step 3: Select the Sale
- Click on the row to select it

#### Step 4: Click "✅ Settle Debt" Button
- Top button bar shows: "✅ Settle Debt"
- Click it to open confirmation dialog

#### Step 5: Confirm Settlement
- Dialog shows:
  - Customer Name
  - Amount to settle (the remaining balance)
- Click **Yes** to confirm
- Click **No** to cancel

#### Step 6: Verification
- Success message shows the settled amount
- Balance is set to ₦0
- Dashboard updates automatically
- Debt table no longer shows this customer (if fully settled)
- Payment receipt is generated

### Example Scenario

```
Customer: Ade Ahmed
Sale Details:
├── Product: Dell Laptop
├── Total Price: ₦500,000
├── Already Paid: ₦200,000
└── Outstanding Balance: ₦300,000

Action: Click "Settle Debt"
Result:
├── Settles ₦300,000
├── New Balance: ₦0
├── Payment recorded automatically
└── Dashboard updates instantly
```

---

## 💳 Customer Balance & Debt System

### Understanding Balances

#### Sale Recording with Partial Payment
When you record a sale:

```
Product Price: ₦50,000
Customer Pays Now: ₦20,000
Balance (Debt): ₦30,000
```

The system **automatically calculates** the balance owed.

#### Debt Tracking Locations

**1. Dashboard Tab**
- Shows **Total Outstanding Balance** (system-wide)
- Shows **Outstanding Customer Debts Table** (per customer)
- Red warning box with total amount owed

**2. Sales & Payments Tab**
- Select any sale with balance > 0
- Click **"Record Payment"** to make partial payments
- Or click **"✅ Settle Debt"** to pay the full balance

**3. Payments History Tab**
- View all payments made
- Search by customer name
- Track payment dates and amounts

### Debt Calculation Formula

```
Outstanding Balance = Total Sales - Total Payments

For Individual Sales:
Balance = Sale Total - Payment Received
```

---

## 📊 Dashboard Features

### Key Metrics
1. **💰 Total Sales** - Sum of all sales transactions
2. **⚠️ Outstanding Balance** - Total system debt
3. **📦 Low Stock Items** - Products with qty ≤ 5
4. **👥 Total Customers** - Count of all customers

### Outstanding Debts Table
Shows:
- Customer Name
- Outstanding Balance (Amount Owed)
- Last Transaction Date

Click on a customer row and use **"✅ Settle Debt"** to pay their balance.

---

## 💳 Sales & Payments Workflow

### Complete Transaction Flow

```
1. RECORD SALE
   ├─ Select Product & Customer
   ├─ Enter Quantity
   ├─ Enter Payment Amount
   └─ Receipt Generated

2. OUTSTANDING BALANCE CREATED
   ├─ Balance = Total - Payment
   └─ Shows in Sales table & Dashboard

3. CUSTOMER MAKES PARTIAL PAYMENT
   ├─ Select Sale
   ├─ Click "Record Payment"
   ├─ Enter amount
   └─ Balance updates automatically

4. CUSTOMER SETTLES REMAINING DEBT
   ├─ Select Sale
   ├─ Click "✅ Settle Debt"
   ├─ Confirm Amount
   └─ Balance becomes ₦0
```

### Recording a Payment on a Sale

1. Go to **Sales & Payments Tab**
2. Find the sale with balance > 0
3. Click to select it
4. Click **"💰 Record Payment"** button
5. Enter payment amount
6. Receipt generated automatically

### Recording a Direct Payment

1. Go to **Sales & Payments Tab**
2. Click **"💰 Record Payment"** button
3. Select customer (even if no specific sale)
4. Enter amount
5. Click "Record Payment"
6. System calculates outstanding balance automatically

---

## 🔐 Role-Based Access

### Admin
- Full access to all features
- Can add/edit/delete products, customers, sales
- Can settle debts
- Can view all reports

### Staff
- Can view products (read-only)
- Can record sales
- Can record payments
- Can settle debts
- Can search and view data
- Cannot delete or modify products/customers

---

## 📱 Quick Reference

### Button Guide

| Button | Tab | Function |
|--------|-----|----------|
| ➕ Add Product | Products | Create new product |
| ✏️ Edit Product | Products | Modify product details |
| 🗑️ Delete Product | Products | Remove product |
| ➕ Add Customer | Customers | Create new customer |
| ✏️ Edit Customer | Customers | Modify customer details |
| 🗑️ Delete Customer | Customers | Remove customer |
| 💳 Record Sale | Sales & Payments | Create new sale |
| 💰 Record Payment | Sales & Payments | Add payment to sale |
| **✅ Settle Debt** | Sales & Payments | **Complete debt settlement** |
| 🗑️ Delete Sale | Sales & Payments | Remove sale |
| 📄 Open Receipt | Sales & Payments | View receipt PDF |
| 🔄 Refresh View | All | Reload data from database |

---

## 🎯 Best Practices

### Debt Management
✅ **DO:**
- Settle debts as soon as customers pay
- Use search to quickly find customers
- Review dashboard daily for outstanding debts
- Generate receipts for all transactions

❌ **DON'T:**
- Leave large unpaid balances
- Delete sales with outstanding balances
- Record duplicate payments
- Settle debt without confirmation

### Search Usage
✅ **DO:**
- Use partial names (e.g., "ade" finds "Ade Ahmed")
- Search by phone numbers
- Use search for large datasets
- Clear search when done to see all records

❌ **DON'T:**
- Expect exact case-sensitivity (searches ignore case)
- Search for special characters
- Leave search active when viewing all data

---

## 🆘 Troubleshooting

### "Balance still shows after settling"
- Click **🔄 Refresh View** to reload the data
- Check dashboard to confirm debt was cleared

### "Can't find a customer to settle"
- Use the search bar in Sales tab
- Search by any part of name
- Check if customer name is spelled correctly

### "Settlement failed"
- Ensure you have selected a valid sale row
- Verify the sale has an outstanding balance (Balance > 0)
- Check that the customer exists in the system

### "Search is not working"
- Ensure the search bar is in focus
- Try clearing the search box and searching again
- Check spelling and try partial matches

---

## 📈 Performance Tips

### For Large Datasets
1. Use search to narrow down records before scrolling
2. Use dashboard debts table instead of full sales table
3. Export audit logs regularly to reduce database size
4. Archive old backups monthly

### Efficient Debt Settlement
1. Review dashboard daily
2. Settle debts immediately when payments arrive
3. Use bulk search for customers with same debt pattern
4. Generate reports for follow-ups

---

## Version Info
- **CMS Stock Manager v1.1**
- **Features:** Dashboard, Products, Customers, Sales, Payments, Search, Debt Settlement
- **Database:** SQLite (offline)
- **Platform:** Windows 7 or later

---

**Last Updated:** January 4, 2026

For issues or feature requests, contact your system administrator.
