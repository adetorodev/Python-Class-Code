# 🏆 BizManager Pro — Business Management System (Capstone)

A complete **Point of Sale (POS) + Inventory + Accounting mini-ERP** desktop
application for small businesses. Combines authentication, inventory, sales,
customers, invoices, coloured receipts and analytics in one app.

## Features

- ✅ **Authentication** — register / login, SHA-256 password hashing, Admin & Staff roles
- ✅ **Inventory** — products, categories, stock tracking, low-stock alerts, search
- ✅ **Point of Sale** — product picker, cart, customer selection, checkout, auto stock reduction
- ✅ **Customers** — add / edit / delete, purchase history
- ✅ **Coloured Receipt** — styled on-screen receipt + PDF invoice export
- ✅ **Reports** — daily sales, monthly revenue, best sellers, category share (Matplotlib charts)
- ✅ **Dashboard** — live stat cards (products, customers, today's sales, low stock)
- ✅ **Admin tools** — user management (add / reset password / delete)

## Technology Stack

| Feature              | Technology |
| -------------------- | ---------- |
| Language             | Python     |
| GUI                  | Tkinter    |
| Database             | SQLite     |
| Reports              | Matplotlib |
| PDF Invoice          | ReportLab  |
| Authentication       | hashlib    |
| Architecture         | OOP        |

## Project Structure

```
CaptoneProject/
│
├── main.py
├── requirements.txt
│
├── database/
│   ├── database.py      # SQLite connection
│   └── tables.py        # schema + seed data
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
│   ├── theme.py            # colour palette + styled widgets
│   ├── login.py
│   ├── dashboard.py
│   ├── products.py
│   ├── customers.py
│   ├── sales.py
│   ├── reports.py
│   └── receipt_window.py   # coloured receipt
│
└── reports/
    └── invoice_generator.py  # PDF invoice (ReportLab)
```

## Installation

```bash
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

### Default accounts

| Role   | Username | Password     |
| ------ | -------- | ------------ |
| Admin  | `admin`  | `admin123`   |
| Staff  | `cashier`| `cashier123` |

## How To Use

1. **Log in** (or register a new account).
2. **Point of Sale** — search a product, add to cart, pick a customer, checkout.
   A coloured receipt appears; export it as **PDF invoice** or **TXT**.
3. **Products** — add/edit/delete products and categories, view low-stock alerts.
4. **Customers** — manage customers and view their purchase history.
5. **Reports** — switch between daily sales, monthly revenue, best sellers and
   category breakdown with live charts.
6. **Users** (Admin only) — add users, reset passwords, delete accounts.

## Sales Flow

```
Login → Dashboard → Point of Sale
                ↓
      Product → Cart → Customer
                ↓
             Checkout
                ↓
     Reduce stock + save sale
                ↓
     Coloured receipt + PDF invoice
```

## Advanced Improvements (Portfolio Level)

- Barcode / QR scanner input
- Email / WhatsApp invoice sending
- PostgreSQL + FastAPI + React cloud version
- Multi-store support
- AI sales prediction & stock forecasting