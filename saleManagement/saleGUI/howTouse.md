# Sales GUI (SQLite) — How to Use

A dark-themed stock & sales app with **SQLite persistence** — products, sales
and stock survive restarts.

## Requirements

- Python 3.8+
- Tkinter (bundled with Python)
- SQLite (built into Python)

> Linux: if Tkinter is missing — `sudo apt install python3-tk`

## 1. Run the App

```bash
python main.py
```

## 2. How to Use

### Add a product

1. Fill in: **Product ID**, **Product Name**, **Price**, **Quantity**
2. Click **➕ Add Product**
3. It appears in the Products list and is saved to `shop.db`

### Sell a product

1. Enter the **Product ID** and **Quantity** in the Sell section
2. Click **💰 Sell**
   - Success → sale recorded, stock updated, total shown
   - Error → *Not enough stock* or *Product not found*
3. Click **🔄 Refresh List** to see updated stock

### View sales

Click **📊 Show Total Sales** — totals include Quantity Sold and Revenue.

### Remove a product

Select a product and click **❌ Delete Product**.

## 3. Files

| File         | Purpose                          |
| ------------ | -------------------------------- |
| `main.py`    | GUI (tkinter)                    |
| `database.py`| SQLite connection & schema       |
| `product.py` | `Product` class                  |
| `inventory.py` | `Inventory` class (add/stock) |
| `sale.py`    | `Sale` class (record/totals)     |
| `shop.db`    | Database (auto-created)          |

## 4. Troubleshooting

| Problem                  | Fix                                        |
| ------------------------ | ------------------------------------------ |
| `No module named 'tkinter'` | `sudo apt install python3-tk`         |
| Numbers error            | Price must be a number, Quantity an integer |
| Data lost                | Shouldn't happen — data is in `shop.db`. Delete it only if you want a fresh start |