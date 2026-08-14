"""
Sales (POS) page for BizManager Pro.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from gui import theme
from services.inventory_service import InventoryService
from services.sales_service import SalesService


class SalesPage(tk.Frame):
    """Point of Sale: pick products, build a cart, checkout and print a receipt."""

    def __init__(self, parent, db, user):
        super().__init__(parent, bg=theme.BG)
        self.db = db
        self.user = user
        self.inventory = InventoryService(db)
        self.sales = SalesService(db)
        self.cart = []  # list of {"product": row, "quantity": int}

        self._build()
        self.refresh_products()
        self.refresh_cart()

    # ---------- UI ----------

    def _build(self):
        header = tk.Frame(self, bg=theme.BG)
        header.pack(fill="x", padx=16, pady=(14, 6))
        theme.label(header, "🛒 Point of Sale", font=theme.FONT_TITLE,
                    fg=theme.TEXT, bg=theme.BG).pack(side="left")

        main = tk.Frame(self, bg=theme.BG)
        main.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        # Left: product picker
        left = theme.card(main)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))

        theme.label(left, "Products", font=theme.FONT_HEAD, fg=theme.TEXT, bg=theme.CARD).pack(anchor="w", padx=14, pady=(12, 4))

        search_row = tk.Frame(left, bg=theme.CARD)
        search_row.pack(fill="x", padx=14, pady=(0, 6))
        self.search = theme.entry(search_row, "Search product...", width=18)
        self.search.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.search.bind("<KeyRelease>", lambda e: self.refresh_products())
        self.search.bind("<Return>", lambda e: self.add_selected_to_cart())

        self.cat_filter = ttk.Combobox(search_row, state="readonly", width=14)
        self.cat_filter.pack(side="left")
        self.cat_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_products())

        table_frame = tk.Frame(left, bg=theme.CARD)
        table_frame.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        self.product_tree = ttk.Treeview(
            table_frame, columns=("id", "name", "cat", "price", "stock"),
            show="headings", selectmode="browse", height=14,
        )
        for col, (text, width) in {
            "id": ("ID", 45), "name": ("Product", 170), "cat": ("Category", 110),
            "price": ("$", 70), "stock": ("Stock", 60),
        }.items():
            self.product_tree.heading(col, text=text)
            self.product_tree.column(col, width=width, anchor="center" if col in ("price", "stock", "id") else "w")
        self.product_tree.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.product_tree.yview)
        self.product_tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.product_tree.bind("<Double-1>", lambda e: self.add_selected_to_cart())

        add_row = tk.Frame(left, bg=theme.CARD)
        add_row.pack(fill="x", padx=14, pady=(0, 12))
        theme.button(add_row, "＋ Add to Cart", self.add_selected_to_cart, color=theme.GREEN).pack(side="left")
        self.qty_var = tk.StringVar(value="1")
        tk.Spinbox(add_row, from_=1, to=999, textvariable=self.qty_var, width=5,
                   bg=theme.ENTRY_BG, fg=theme.TEXT, buttonbackground=theme.CARD_ALT,
                   relief="flat", highlightthickness=1, highlightbackground=theme.BORDER,
                   font=theme.FONT_BODY).pack(side="left", padx=8)

        # Right: cart
        right = theme.card(main)
        right.pack(side="right", fill="both", expand=True, padx=(8, 0))

        theme.label(right, "Current Sale", font=theme.FONT_HEAD, fg=theme.TEXT, bg=theme.CARD).pack(anchor="w", padx=14, pady=(12, 4))

        cust_row = tk.Frame(right, bg=theme.CARD)
        cust_row.pack(fill="x", padx=14, pady=(0, 6))
        theme.label(cust_row, "Customer:", font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(side="left")
        self.customer_var = tk.StringVar()
        self.customer_box = ttk.Combobox(cust_row, textvariable=self.customer_var, state="readonly", width=22)
        self.customer_box.pack(side="left", padx=(6, 0))
        self._load_customers()

        cart_frame = tk.Frame(right, bg=theme.CARD)
        cart_frame.pack(fill="both", expand=True, padx=14, pady=(0, 6))
        self.cart_tree = ttk.Treeview(
            cart_frame, columns=("name", "qty", "price", "total"),
            show="headings", selectmode="extended", height=10,
        )
        for col, (text, width) in {
            "name": ("Item", 150), "qty": ("Qty", 45), "price": ("$", 55), "total": ("Total", 70),
        }.items():
            self.cart_tree.heading(col, text=text)
            self.cart_tree.column(col, width=width, anchor="center" if col != "name" else "w")
        self.cart_tree.pack(side="left", fill="both", expand=True)
        cscroll = ttk.Scrollbar(cart_frame, orient="vertical", command=self.cart_tree.yview)
        self.cart_tree.configure(yscrollcommand=cscroll.set)
        cscroll.pack(side="right", fill="y")

        cart_actions = tk.Frame(right, bg=theme.CARD)
        cart_actions.pack(fill="x", padx=14, pady=(0, 6))
        theme.ghost_button(cart_actions, "－ Remove", self.remove_selected, color=theme.RED).pack(side="left", padx=(0, 6))
        theme.ghost_button(cart_actions, "＋ Qty", self.increase_qty, color=theme.BLUE).pack(side="left", padx=(0, 6))
        theme.ghost_button(cart_actions, "－ Qty", self.decrease_qty, color=theme.BLUE).pack(side="left", padx=(0, 6))
        theme.ghost_button(cart_actions, "✕ Clear", self.clear_cart, color=theme.RED).pack(side="right")

        total_card = tk.Frame(right, bg=theme.CARD_ALT)
        total_card.pack(fill="x", padx=14, pady=(6, 10))
        theme.label(total_card, "TOTAL", font=theme.FONT_HEAD, fg=theme.MUTED, bg=theme.CARD_ALT).pack(side="left", padx=14, pady=10)
        self.total_label = theme.label(total_card, "$0.00", font=(theme.FONT, 24, "bold"),
                                       fg=theme.GREEN, bg=theme.CARD_ALT)
        self.total_label.pack(side="right", padx=14, pady=10)

        theme.button(right, "💳 CHECKOUT", self.checkout, color=theme.PRIMARY, width=26, pady=14).pack(padx=14, pady=(0, 14))

    def _load_customers(self):
        customers = self.sales.all_customers()
        self.customer_map = {f"{c['name']} ({c['id']})": c["id"] for c in customers}
        self.customer_box["values"] = list(self.customer_map.keys())
        self.customer_box.set(list(self.customer_map.keys())[0] if self.customer_map else "")

    # ---------- products ----------

    def refresh_products(self):
        for row in self.product_tree.get_children():
            self.product_tree.delete(row)

        categories = [("", "All Categories")] + [(c["id"], c["name"]) for c in self.inventory.all_categories()]
        if not self.cat_filter["values"]:
            self.cat_filter["values"] = [name for _id, name in categories]

        term = self.search.get().strip()
        selected_cat = self.cat_filter.get()
        cat_id = None
        for cid, name in categories:
            if name == selected_cat:
                cat_id = cid
                break

        products = self.inventory.search_products(term, cat_id)
        for p in products:
            stock_color = theme.AMBER if p["quantity"] <= p["low_stock_threshold"] else theme.TEXT
            self.product_tree.insert("", "end", iid=str(p["id"]),
                                     values=(p["id"], p["name"], p["category_name"] or "-",
                                             f"{p['price']:.2f}", p["quantity"]))
            self.product_tree.item(str(p["id"]), tags=("stock",))
        self.product_tree.tag_configure("stock", foreground=theme.TEXT)

    def add_selected_to_cart(self):
        sel = self.product_tree.selection()
        if not sel:
            return
        product = self.inventory.get_product(int(sel[0]))
        try:
            qty = int(self.qty_var.get())
        except ValueError:
            qty = 1
        if qty < 1:
            qty = 1
        self.add_to_cart(product, qty)

    def add_to_cart(self, product, quantity):
        if product["quantity"] < quantity:
            messagebox.showerror("Error", f"Only {product['quantity']} in stock.")
            return
        for item in self.cart:
            if item["product"]["id"] == product["id"]:
                item["quantity"] += quantity
                self.refresh_cart()
                return
        self.cart.append({"product": product, "quantity": quantity})
        self.refresh_cart()

    # ---------- cart ----------

    def refresh_cart(self):
        for row in self.cart_tree.get_children():
            self.cart_tree.delete(row)
        for i, item in enumerate(self.cart):
            p = item["product"]
            self.cart_tree.insert("", "end", iid=str(i),
                                  values=(p["name"], item["quantity"], f"{p['price']:.2f}",
                                          f"{p['price'] * item['quantity']:.2f}"))
        total = sum(item["product"]["price"] * item["quantity"] for item in self.cart)
        self.total_label.config(text=f"${total:.2f}")

    def selected_indices(self):
        return [int(iid) for iid in self.cart_tree.selection()]

    def remove_selected(self):
        indices = sorted(self.selected_indices(), reverse=True)
        for i in indices:
            if 0 <= i < len(self.cart):
                del self.cart[i]
        self.refresh_cart()

    def increase_qty(self):
        for i in self.selected_indices():
            if i < len(self.cart):
                p = self.cart[i]["product"]
                if self.cart[i]["quantity"] < p["quantity"]:
                    self.cart[i]["quantity"] += 1
        self.refresh_cart()

    def decrease_qty(self):
        for i in self.selected_indices():
            if i < len(self.cart):
                self.cart[i]["quantity"] -= 1
                if self.cart[i]["quantity"] <= 0:
                    del self.cart[i]
        self.refresh_cart()

    def clear_cart(self):
        self.cart = []
        self.refresh_cart()

    # ---------- checkout ----------

    def checkout(self):
        if not self.cart:
            messagebox.showinfo("Checkout", "Cart is empty.")
            return

        customer_id = self.customer_map.get(self.customer_var.get())
        if customer_id is None:
            customer_id = 1  # Walk-in Customer

        try:
            sale_id = self.sales.checkout(self.cart, customer_id, self.user["id"])
        except ValueError as e:
            messagebox.showerror("Checkout Failed", str(e))
            return

        sale = self.sales.get_sale(sale_id)
        items = self.sales.sale_items(sale_id)
        self.clear_cart()
        self.refresh_products()

        from gui.receipt_window import ReceiptWindow
        ReceiptWindow(self, self.db, sale, items)