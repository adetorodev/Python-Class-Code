# Sales Terminal — How to Use

A stock & sales management app: add products, sell them, and see total sales.
Data is stored **in memory** (lost when the app closes).

## Requirements

- Python 3.8+
- Tkinter (bundled with Python)

> Linux: if Tkinter is missing — `sudo apt install python3-tk`

## 1. Run the App

```bash
python main.py
```

## 2. How to Use

### Add a product

1. Fill in: **Product ID**, **Product Name**, **Price**, **Quantity**
2. Click **Add Product**
3. It appears in the Products list as:

   ```
   001 | Laptop | $800 | Stock: 5
   ```

### Sell a product

1. Enter the **Product ID** and **Quantity** in the Sell section
2. Click **Sell**
   - Success → shows the sale total (`$1600` for 2 × $800)
   - Error → *Not enough stock* or *Product not found*
3. Stock is reduced automatically in the list

### View sales

Click **Show Total Sales** to see the running total.

## 3. Troubleshooting

| Problem                | Fix                                         |
| ---------------------- | ------------------------------------------- |
| `No module named 'tkinter'` | `sudo apt install python3-tk`          |
| Numbers error          | Price must be a number, Quantity an integer |
| Data disappears        | Expected — this version stores in memory only. Use **saleGUI** for persistent storage |