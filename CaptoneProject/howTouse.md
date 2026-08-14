# BizManager Pro — How to Use

A full **Point of Sale + Inventory + Accounting** desktop app (Tkinter + SQLite).

## Requirements

- Python 3.10+
- A graphical desktop environment (not SSH)

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Libraries:

- `matplotlib` — reports & charts
- `reportlab` — PDF invoices

> On Linux, if Tkinter is missing: `sudo apt install python3-tk`

## 2. Run the App

```bash
python main.py
```

## 3. Login

Default accounts:

| Role   | Username | Password     |
| ------ | -------- | ------------ |
| Admin  | `admin`  | `admin123`   |
| Staff  | `cashier`| `cashier123` |

You can also register a new account on the **Register** tab.

## 4. How to Use Each Page

| Page           | What you can do                                                                 |
| -------------- | ------------------------------------------------------------------------------- |
| Dashboard      | See live stats (products, customers, today's sales, low-stock alerts)            |
| Point of Sale  | Search product → **＋ Add to Cart** → pick customer → **CHECKOUT** → receipt      |
| Products       | Add / edit / delete products, manage categories, search, view low stock          |
| Customers      | Add / edit / delete customers, view purchase history                             |
| Reports        | Daily sales, monthly revenue, best sellers, category breakdown (with charts)     |
| Users (Admin)  | Add users, reset passwords, delete accounts                                      |

### Making a sale

1. Open **Point of Sale**
2. Type in the search box (or pick from the list), double-click a product
3. Set the quantity spinner, click **＋ Add to Cart**
4. Select a customer (default is *Walk-in Customer*)
5. Click **💳 CHECKOUT**
6. A **coloured receipt** opens — save as **PDF invoice** or **TXT**

## 5. Data

- Everything is stored in `database.db` (SQLite, created automatically)
- The database is seeded with demo products/customers on first run
- PDF invoices are saved wherever you choose with the save dialog

## 6. Troubleshooting

| Problem                        | Fix                                                        |
| ------------------------------ | ---------------------------------------------------------- |
| `ModuleNotFoundError: tkinter` | `sudo apt install python3-tk`                              |
| "All wedge sizes are zero"     | No sales yet — this is fixed; the chart shows a placeholder |
| Password reset                 | As Admin, Users → select user → **Reset Password** (→ `newpass123`) |
