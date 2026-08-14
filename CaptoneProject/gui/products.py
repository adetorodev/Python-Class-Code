"""
Products (Inventory) page for BizManager Pro.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from gui import theme
from services.inventory_service import InventoryService


class ProductsPage(tk.Frame):
    """Inventory management: products, categories and stock."""

    def __init__(self, parent, db, role):
        super().__init__(parent, bg=theme.BG)
        self.db = db
        self.service = InventoryService(db)
        self.role = role
        self._build()
        self.refresh()

    # ---------- UI ----------

    def _build(self):
        header = tk.Frame(self, bg=theme.BG)
        header.pack(fill="x", padx=16, pady=(14, 6))
        theme.label(header, "📦 Inventory Management", font=theme.FONT_TITLE,
                    fg=theme.TEXT, bg=theme.BG).pack(side="left")

        # Search bar
        right = tk.Frame(header, bg=theme.BG)
        right.pack(side="right")
        self.search = theme.entry(right, "Search products...", width=22)
        self.search.pack(side="left", padx=(0, 6))
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        theme.ghost_button(right, "Search", lambda: self.refresh(), color=theme.BLUE).pack(side="left")

        # Toolbar
        bar = tk.Frame(self, bg=theme.BG)
        bar.pack(fill="x", padx=16, pady=(0, 8))
        theme.button(bar, "＋ Add Product", self.open_add, color=theme.GREEN).pack(side="left", padx=(0, 6))
        theme.ghost_button(bar, "✎ Edit", self.open_edit, color=theme.BLUE).pack(side="left", padx=(0, 6))
        theme.ghost_button(bar, "🗑 Delete", self.delete_selected, color=theme.RED).pack(side="left", padx=(0, 6))
        theme.ghost_button(bar, "＋ Category", self.open_category, color=theme.AMBER).pack(side="left", padx=(0, 6))
        theme.ghost_button(bar, "⬇ Low Stock", self.show_low_stock, color=theme.AMBER).pack(side="left", padx=(0, 6))
        theme.ghost_button(bar, "🔄 All", self.refresh, color=theme.CYAN).pack(side="left")

        if self.role != "Admin":
            for w in (bar.winfo_children()):
                if w.cget("text") in ("🗑 Delete", "＋ Category"):
                    w.config(state="disabled")

        # Table
        table_frame = theme.card(self)
        table_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.tree = ttk.Treeview(
            table_frame,
            columns=("id", "name", "category", "price", "qty", "status"),
            show="headings",
            selectmode="browse",
        )
        headings = {
            "id": ("ID", 60),
            "name": ("Product", 220),
            "category": ("Category", 150),
            "price": ("Price ($)", 100),
            "qty": ("Stock", 80),
            "status": ("Status", 100),
        }
        for col, (text, width) in headings.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w" if col in ("name", "category") else "center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y", pady=10)
        self.tree.bind("<Double-1>", lambda e: self.open_edit())

    # ---------- data ----------

    def refresh(self, products=None):
        for row in self.tree.get_children():
            self.tree.delete(row)
        if products is None:
            products = self.service.search_products(self.search.get().strip())
        for p in products:
            status = "⚠ Low" if p["quantity"] <= p["low_stock_threshold"] else "OK"
            color = "orange" if p["quantity"] <= p["low_stock_threshold"] else "green"
            self.tree.insert(
                "", "end",
                iid=str(p["id"]),
                values=(p["id"], p["name"], p["category_name"] or "-",
                        f"{p['price']:.2f}", p["quantity"], status),
                tags=(color,),
            )
        self.tree.tag_configure("orange", foreground=theme.AMBER)
        self.tree.tag_configure("green", foreground=theme.GREEN)

    def show_low_stock(self):
        self.refresh(self.service.low_stock())

    def selected_product(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.service.get_product(int(sel[0]))

    # ---------- dialogs ----------

    def open_add(self):
        ProductDialog(self, self.service, None)

    def open_edit(self):
        product = self.selected_product()
        if not product:
            messagebox.showinfo("Edit", "Select a product first.")
            return
        ProductDialog(self, self.service, product)

    def delete_selected(self):
        product = self.selected_product()
        if not product:
            messagebox.showinfo("Delete", "Select a product first.")
            return
        if messagebox.askyesno("Delete", f"Delete '{product['name']}'?"):
            self.service.delete_product(product["id"])
            self.refresh()

    def open_category(self):
        CategoryDialog(self, self.service)


class ProductDialog(tk.Toplevel):
    """Add / edit product dialog."""

    def __init__(self, parent, service, product):
        super().__init__(parent)
        self.service = service
        self.product = product
        self.title("Edit Product" if product else "Add Product")
        self.configure(bg=theme.CARD)
        self.geometry("360x380")
        self.transient(parent.winfo_toplevel())
        self.grab_set()

        pad = tk.Frame(self, bg=theme.CARD)
        pad.pack(fill="both", expand=True, padx=20, pady=18)

        theme.label(pad, "Product details", font=theme.FONT_HEAD, fg=theme.TEXT, bg=theme.CARD).pack(anchor="w", pady=(0, 8))

        def field(label_text, holder, show=None):
            theme.label(pad, label_text, font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(anchor="w", pady=(8, 2))
            box = theme.entry(pad, holder, show=show)
            box.pack(fill="x")
            return box

        self.name = field("Product name", "e.g. Laptop")
        self.cat_var = tk.StringVar()
        theme.label(pad, "Category", font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(anchor="w", pady=(8, 2))
        self.cat = ttk.Combobox(pad, textvariable=self.cat_var, state="readonly", width=30)
        cats = service.all_categories()
        self.cat_map = {c["name"]: c["id"] for c in cats}
        self.cat["values"] = list(self.cat_map.keys())
        self.cat.pack(fill="x")
        self.price = field("Price ($)", "0.00")
        self.quantity = field("Quantity", "0")

        if product:
            self.name.insert(0, product["name"])
            self.cat.set(product["category_name"] or "")
            self.price.insert(0, f"{product['price']:.2f}")
            self.quantity.insert(0, str(product["quantity"]))

        row = tk.Frame(pad, bg=theme.CARD)
        row.pack(pady=(20, 0))
        theme.button(row, "Save", self.save, color=theme.GREEN).pack(side="left", padx=6)
        theme.ghost_button(row, "Cancel", self.destroy, color=theme.MUTED).pack(side="left", padx=6)

    def save(self):
        try:
            price = float(self.price.get())
            quantity = int(self.quantity.get())
        except ValueError:
            messagebox.showerror("Error", "Price and Quantity must be numbers.", parent=self)
            return
        category_id = self.cat_map.get(self.cat_var.get())
        name = self.name.get().strip()
        if not name:
            messagebox.showerror("Error", "Product name required.", parent=self)
            return

        if self.product:
            self.service.update_product(self.product["id"], name, category_id, price, quantity)
        else:
            self.service.add_product(name, category_id, price, quantity)
        self.destroy()
        self.master.refresh()


class CategoryDialog(tk.Toplevel):
    """Add / manage categories."""

    def __init__(self, parent, service):
        super().__init__(parent)
        self.service = service
        self.title("Categories")
        self.configure(bg=theme.CARD)
        self.geometry("300x340")
        self.transient(parent.winfo_toplevel())
        self.grab_set()

        pad = tk.Frame(self, bg=theme.CARD)
        pad.pack(fill="both", expand=True, padx=16, pady=16)

        theme.label(pad, "Categories", font=theme.FONT_HEAD, fg=theme.TEXT, bg=theme.CARD).pack(anchor="w")

        self.name = theme.entry(pad, "New category name")
        self.name.pack(fill="x", pady=(10, 6))
        theme.button(pad, "Add Category", self.add, color=theme.GREEN).pack(fill="x")

        theme.label(pad, "Existing categories", font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(anchor="w", pady=(12, 4))
        self.list = tk.Listbox(pad, bg=theme.ENTRY_BG, fg=theme.TEXT, relief="flat",
                               highlightthickness=1, highlightbackground=theme.BORDER, font=theme.FONT_BODY)
        self.list.pack(fill="both", expand=True)
        self._reload()

    def _reload(self):
        self.list.delete(0, tk.END)
        for c in self.service.all_categories():
            self.list.insert(tk.END, c["name"])

    def add(self):
        try:
            self.service.add_category(self.name.get())
        except ValueError as e:
            messagebox.showerror("Error", str(e), parent=self)
            return
        self.name.delete(0, tk.END)
        self._reload()