import tkinter as tk
from tkinter import messagebox


from database import Database
from product import Product
from inventory import Inventory
from sale import Sale


# -----------------------------
# Color Palette
# -----------------------------

BG          = "#0f172a"   # deep navy background
HEADER      = "#4f46e5"   # indigo header
CARD        = "#1e293b"   # card background
CARD_ALT    = "#334155"   # lighter card
ENTRY_BG    = "#0b1120"   # entry background
TEXT        = "#f8fafc"   # main text
MUTED       = "#94a3b8"   # muted / placeholder text
GREEN       = "#22c55e"   # add button
BLUE        = "#3b82f6"   # sell button
GOLD        = "#f59e0b"   # total sales button
RED         = "#ef4444"   # danger / delete
BORDER      = "#475569"   # border color

FONT_TITLE  = ("Arial", 18, "bold")
FONT_HEAD   = ("Arial", 12, "bold")
FONT_BODY   = ("Arial", 11)
FONT_BTN    = ("Arial", 11, "bold")


# -----------------------------
# Application Objects
# -----------------------------

db = Database()
inventory = Inventory(db)
sales = Sale(db)


# -----------------------------
# Helper: styled widgets
# -----------------------------

def styled_button(parent, text, color, command):
    return tk.Button(
        parent,
        text=text,
        font=FONT_BTN,
        bg=color,
        fg="#ffffff",
        activebackground=color,
        activeforeground="#ffffff",
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=18,
        pady=8,
        command=command,
    )


def styled_entry(parent, placeholder):
    entry = tk.Entry(
        parent,
        font=FONT_BODY,
        bg=ENTRY_BG,
        fg=TEXT,
        insertbackground=TEXT,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=GREEN,
    )
    entry.insert(0, placeholder)
    entry.bind("<FocusIn>", lambda e: _clear_placeholder(e, placeholder))
    entry.bind("<FocusOut>", lambda e: _restore_placeholder(e, placeholder))
    return entry


def _clear_placeholder(event, placeholder):
    if event.widget.get() == placeholder:
        event.widget.delete(0, tk.END)


def _restore_placeholder(event, placeholder):
    if event.widget.get() == "":
        event.widget.insert(0, placeholder)


def section_label(parent, text):
    return tk.Label(
        parent,
        text=text,
        font=FONT_HEAD,
        bg=CARD,
        fg=GOLD,
    )


# -----------------------------
# Logic Functions
# -----------------------------

def add_product():
    product_id = id_entry.get().strip()
    name = name_entry.get().strip()
    try:
        price = float(price_entry.get())
        quantity = int(quantity_entry.get())
    except ValueError:
        messagebox.showerror("Error", "Price and Quantity must be numbers.")
        return

    if not product_id or not name or product_id == "Product ID":
        messagebox.showerror("Error", "Please enter a valid Product ID and Name.")
        return

    product = Product(product_id, name, price, quantity)
    inventory.add_product(product)

    for entry in (id_entry, name_entry, price_entry, quantity_entry):
        entry.delete(0, tk.END)

    messagebox.showinfo("Success", f"Product '{name}' added to stock.")
    display_products()


def sell_product():
    product_id = sell_id_entry.get().strip()
    try:
        quantity = int(sell_quantity_entry.get())
    except ValueError:
        messagebox.showerror("Error", "Quantity must be a number.")
        return

    if quantity <= 0:
        messagebox.showerror("Error", "Quantity must be greater than zero.")
        return

    product = inventory.get_product(product_id)

    if product:
        result = sales.make_sale(product, quantity)
        if result is not None:
            inventory.update_quantity(product_id, product.quantity)
            messagebox.showinfo(
                "Sale Successful",
                f"Sold {quantity} x {product.name}\nTotal: ${result}",
            )
        else:
            messagebox.showerror("Error", "Not enough stock.")
    else:
        messagebox.showerror("Error", "Product not found.")

    sell_quantity_entry.delete(0, tk.END)
    display_products()


def show_sales():
    messagebox.showinfo(
        "Total Sales",
        f"Total Sales: ${sales.total_sales()}",
    )


def show_sales_history():
    history = sales.show_sales()

    win = tk.Toplevel(window)
    win.title("Sales History")
    win.configure(bg=BG)
    win.geometry("520x400")

    tk.Label(
        win,
        text="SALES HISTORY",
        font=FONT_HEAD,
        bg=BG,
        fg=GOLD,
    ).pack(pady=(14, 4))

    box = tk.Listbox(
        win,
        font=("Courier", 11),
        bg=ENTRY_BG,
        fg=TEXT,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=BORDER,
    )
    box.pack(fill="both", expand=True, padx=14, pady=(4, 10))

    for product, quantity, total, timestamp in history:
        box.insert(tk.END, f"{timestamp}  {product}  x{quantity}  ${total}")

    if not history:
        box.insert(tk.END, "No sales recorded yet.")

    styled_button(win, "CLOSE", RED, win.destroy).pack(pady=(0, 12))


def on_close():
    db.close()
    window.destroy()


def display_products():
    products_box.delete(0, tk.END)

    for product in inventory.show_products():
        products_box.insert(tk.END, str(product))


# -----------------------------
# GUI Window
# -----------------------------

window = tk.Tk()
window.title("Stock & Sales Management System")
window.configure(bg=BG)
window.geometry("780x680")
window.minsize(700, 600)


# Header banner

header = tk.Frame(window, bg=HEADER, height=70)
header.pack(fill="x")

tk.Label(
    header,
    text="STOCK & SALES MANAGEMENT",
    font=FONT_TITLE,
    bg=HEADER,
    fg="#ffffff",
).pack(pady=18)

sub = tk.Frame(window, bg=BG)
sub.pack(fill="x")
tk.Label(
    sub,
    text="Add products, sell stock and track your revenue.",
    font=("Arial", 10, "italic"),
    bg=BG,
    fg=MUTED,
).pack(pady=(10, 0))


# Main content: two cards side by side

content = tk.Frame(window, bg=BG)
content.pack(fill="both", expand=True, padx=16, pady=10)


# --- Add Product Card ---

add_card = tk.Frame(content, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
add_card.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=4)

section_label(add_card, "  +  ADD PRODUCT  ").pack(anchor="w", padx=14, pady=(14, 4))

add_body = tk.Frame(add_card, bg=CARD)
add_body.pack(fill="both", expand=True, padx=14, pady=8)

def add_field(parent, placeholder):
    label = tk.Label(
        parent, text=placeholder, font=("Arial", 10), bg=CARD, fg=MUTED
    ).pack(anchor="w", pady=(6, 2))
    entry = styled_entry(parent, placeholder)
    entry.pack(fill="x", ipady=6)
    return entry

id_entry = add_field(add_body, "Product ID")
name_entry = add_field(add_body, "Product Name")
price_entry = add_field(add_body, "Price")
quantity_entry = add_field(add_body, "Quantity")

tk.Frame(add_card, bg=CARD, height=4).pack()

styled_button(add_card, "ADD PRODUCT", GREEN, add_product).pack(pady=(4, 16))


# --- Sell Product Card ---

sell_card = tk.Frame(content, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
sell_card.pack(side="right", fill="both", expand=True, padx=(8, 0), pady=4)

section_label(sell_card, "  -  SELL PRODUCT  ").pack(anchor="w", padx=14, pady=(14, 4))

sell_body = tk.Frame(sell_card, bg=CARD)
sell_body.pack(fill="both", expand=True, padx=14, pady=8)

sell_id_entry = add_field(sell_body, "Product ID")
sell_quantity_entry = add_field(sell_body, "Quantity")

tk.Frame(sell_card, bg=CARD, height=4).pack()

styled_button(sell_card, "SELL", BLUE, sell_product).pack(pady=(4, 8))
styled_button(sell_card, "SHOW TOTAL SALES", GOLD, show_sales).pack(pady=(0, 8))
styled_button(sell_card, "SALES HISTORY", GREEN, show_sales_history).pack(pady=(0, 16))


# --- Products Display Card ---

list_card = tk.Frame(window, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
list_card.pack(fill="both", expand=True, padx=16, pady=(0, 10))

tk.Label(
    list_card,
    text="CURRENT STOCK",
    font=FONT_HEAD,
    bg=CARD,
    fg=GOLD,
).pack(anchor="w", padx=14, pady=(10, 2))

products_box = tk.Listbox(
    list_card,
    font=("Courier", 11),
    bg=ENTRY_BG,
    fg=TEXT,
    selectbackground=BLUE,
    selectforeground="#ffffff",
    relief="flat",
    bd=0,
    highlightthickness=1,
    highlightbackground=BORDER,
    height=8,
)
products_box.pack(fill="both", expand=True, padx=14, pady=(4, 14))


# Status bar

status = tk.Label(
    window,
    text="Ready",
    font=("Arial", 9),
    bg=CARD_ALT,
    fg=MUTED,
    anchor="w",
)
status.pack(fill="x")


window.protocol("WM_DELETE_WINDOW", on_close)

window.mainloop()