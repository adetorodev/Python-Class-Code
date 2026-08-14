# 🏆 FINAL CAPSTONE PROJECT

# Business Management System (Python)

A **Business Management System** is a complete small-business application that combines:

* User authentication
* Inventory management
* Sales processing
* Customer management
* Invoice generation
* Receipt printing
* Business reports

This project demonstrates real-world Python skills:

✅ Python OOP
✅ SQLite Database
✅ GUI Development (Tkinter)
✅ CRUD Operations
✅ Data Validation
✅ Reports & Analytics
✅ File Handling
✅ Software Architecture

---

# 1. Project Overview

## Application Name

**BizManager Pro**

A desktop application for managing a small shop.

Example businesses:

* Clothing store
* Electronics shop
* Pharmacy
* Grocery store
* Book store

---

# 2. Technology Stack

| Feature              | Technology |
| -------------------- | ---------- |
| Programming Language | Python     |
| GUI                  | Tkinter    |
| Database             | SQLite     |
| Reports              | Matplotlib |
| PDF Invoice          | ReportLab  |
| Authentication       | Hashlib    |
| Architecture         | OOP        |

---

# 3. System Architecture

```
business_management_system/

│
├── main.py
│
├── database/
│   ├── database.py
│   └── tables.py
│
├── models/
│   ├── user.py
│   ├── product.py
│   ├── customer.py
│   └── sale.py
│
├── services/
│   ├── auth_service.py
│   ├── inventory_service.py
│   ├── sales_service.py
│   └── report_service.py
│
├── gui/
│   ├── login.py
│   ├── dashboard.py
│   ├── products.py
│   ├── sales.py
│   └── reports.py
│
├── reports/
│   └── invoice_generator.py
│
└── database.db

```

---

# 4. Database Design

## Tables

### Users

Stores system users.

```
users

id
username
password
role

```

Example:

| id | username | role  |
| -- | -------- | ----- |
| 1  | admin    | Admin |
| 2  | cashier  | Staff |

---

## Categories

```
categories

id
name

```

Example:

```
Electronics
Clothing
Food

```

---

## Products

```
products

id
name
category_id
price
quantity

```

Example:

| Product | Price | Stock |
| ------- | ----- | ----- |
| Laptop  | 500   | 10    |
| Mouse   | 20    | 50    |

---

## Customers

```
customers

id
name
phone
email

```

---

## Sales

```
sales

id
customer_id
user_id
total
date

```

---

## Sale Items

```
sale_items

id
sale_id
product_id
quantity
price

```

---

# 5. Database Connection

`database/database.py`

```python
import sqlite3


class Database:

    """
    Handles SQLite database connection.
    """

    def __init__(self):

        self.connection = sqlite3.connect(
            "database.db"
        )

        self.cursor = self.connection.cursor()



    def execute(self, query, data=()):

        """
        Execute SQL commands.
        """

        self.cursor.execute(
            query,
            data
        )

        self.connection.commit()



    def fetch(self, query, data=()):

        """
        Retrieve records.
        """

        self.cursor.execute(
            query,
            data
        )

        return self.cursor.fetchall()

```

---

# 6. Authentication System

Features:

* Register users
* Login
* Password encryption
* User roles

## User Model

`models/user.py`

```python
import hashlib



class User:


    """
    Represents system users.
    """


    def __init__(
        self,
        username,
        password,
        role
    ):

        self.username = username

        self.password = self.hash_password(
            password
        )

        self.role = role



    def hash_password(self,password):

        """
        Encrypt password.
        """

        return hashlib.sha256(
            password.encode()
        ).hexdigest()

```

---

# 7. Inventory Management

Features:

✅ Add Products
✅ Update Stock
✅ Delete Products
✅ Search Products
✅ Category Management

Example:

```python
class Product:


    """
    Represents store products.
    """


    def __init__(
        self,
        name,
        price,
        quantity
    ):

        self.name=name

        self.price=price

        self.quantity=quantity



    def reduce_stock(self,amount):

        """
        Reduce product quantity after sale.
        """

        self.quantity -= amount

```

---

# 8. Sales System

Sales process:

```
Customer selects product

        ↓

System checks stock

        ↓

Create invoice

        ↓

Reduce inventory

        ↓

Save transaction

```

Example:

```python
class Sale:


    """
    Handles sales transactions.
    """

    def __init__(self):

        self.items=[]



    def add_item(
        self,
        product,
        quantity
    ):

        self.items.append(
            {
                "product":product,
                "quantity":quantity
            }
        )



    def calculate_total(self):

        total=0


        for item in self.items:

            total += (
                item["product"].price *
                item["quantity"]
            )


        return total

```

---

# 9. Customer Management

Features:

* Add customer
* Update customer
* View purchase history

Example:

```python
class Customer:


    """
    Stores customer information.
    """


    def __init__(
        self,
        name,
        phone
    ):

        self.name=name

        self.phone=phone

```

---

# 10. Invoice Generator

Using ReportLab:

```python
from reportlab.pdfgen import canvas



def create_invoice(customer,total):

    """
    Generate PDF invoice.
    """


    pdf = canvas.Canvas(
        "invoice.pdf"
    )


    pdf.drawString(
        100,
        800,
        "Business Invoice"
    )


    pdf.drawString(
        100,
        760,
        f"Customer: {customer}"
    )


    pdf.drawString(
        100,
        720,
        f"Total: ${total}"
    )


    pdf.save()

```

---

# 11. Reporting System

Reports:

## Daily Sales

Example:

```
Today Sales

Orders: 25

Revenue:
$2,500

```

## Monthly Revenue

```
January Revenue

$45,000

```

## Best Selling Products

```
1. Laptop
2. Shoes
3. Phone

```

Example:

```python
class Report:


    """
    Generates business reports.
    """



    def daily_sales(self,sales):


        total=0


        for sale in sales:

            total += sale


        return total

```

---

# 12. Tkinter GUI Structure

Main Dashboard:

```
--------------------------------

 BizManager Pro


[Products]

[Customers]

[Sales]

[Reports]


--------------------------------

```

Example:

```python
import tkinter as tk



window=tk.Tk()


window.title(
    "Business Management System"
)


window.geometry(
    "900x600"
)



button=tk.Button(
    window,
    text="Products"
)


button.pack()



window.mainloop()

```

---

# 13. Dashboard Features

After login:

```
Welcome Admin


--------------------------------

Products
120


Customers
450


Today's Sales
$2,300


Stock Alerts
5


--------------------------------

```

---

# 14. User Roles

## Admin

Can:

✅ Add users
✅ Manage products
✅ View reports
✅ Delete records

---

## Cashier

Can:

✅ Create sales
✅ Print receipts
✅ View customers

---

# 15. Complete Application Flow

```
START

 |

Login/Register

 |

Dashboard

 |

----------------------

|        |            |

Inventory Sales    Reports


|

Database


|

Invoice


|

END

```

---

# 16. Final Features Checklist

## Authentication

✅ Registration
✅ Login
✅ Password hashing
✅ Roles

## Inventory

✅ Products
✅ Categories
✅ Stock tracking

## Sales

✅ Customers
✅ Shopping cart
✅ Invoice generation
✅ Receipt printing

## Reports

✅ Daily sales
✅ Monthly revenue
✅ Best-selling products

---

# 17. Advanced Improvements (Portfolio Level)

Future upgrades:

### Cloud Version

Replace SQLite:

```
SQLite

↓

PostgreSQL

↓

FastAPI Backend

↓

React Frontend

```

---

### Add:

* Barcode scanner
* Email receipts
* WhatsApp invoice sending
* Multi-store support
* Employee attendance
* Online dashboard
* AI sales prediction
* Stock forecasting

---

This capstone project is equivalent to a real **Point of Sale (POS) + Inventory + Accounting mini ERP system** and is strong enough for a Python portfolio project.
