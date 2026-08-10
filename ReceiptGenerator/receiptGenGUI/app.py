"""ReceiptGen GUI — Tkinter desktop version of the ReceiptGenerator web app."""
import os
import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox
from tkinter import ttk

import db
import pdf_utils

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PAYMENT_METHODS = ["", "Cash", "Card", "Bank Transfer", "Mobile Money"]
STATUSES = ["draft", "sent", "paid"]
THEMES = ["classic", "dark", "light"]
CURRENCIES = ["USD", "EUR", "GBP", "KES", "NGN", "ZAR", "GHS", "XOF", "TZS", "UGX"]
FONT = ("Segoe UI", 10)

BUSINESS_FIELDS = [
    ("business_name", "Business name"),
    ("address", "Address"),
    ("email", "Email"),
    ("phone", "Phone"),
    ("website", "Website"),
    ("tax_number", "Tax number"),
    ("currency", "Currency"),
]
CUSTOMER_FIELDS = [("name", "Name"), ("email", "Email"), ("phone", "Phone"), ("address", "Address")]


class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("ReceiptGen - Login")
        self.root.geometry("420x400")
        self.root.resizable(False, False)

        self.mode = tk.StringVar(value="login")
        self.name = tk.StringVar()
        self.email = tk.StringVar()
        self.password = tk.StringVar()
        self.status = tk.StringVar()

        self.frame = ttk.Frame(root, padding=24)
        self.frame.pack(fill="both", expand=True)
        self.render()

    def clear(self):
        for widget in self.frame.winfo_children():
            widget.destroy()

    def render(self):
        self.clear()
        is_login = self.mode.get() == "login"

        ttk.Label(self.frame, text="ReceiptGen",
                  font=("Segoe UI", 20, "bold")).pack(pady=(0, 2))
        ttk.Label(self.frame, text="Login to manage your receipts",
                  font=("Segoe UI", 10)).pack(pady=(0, 16))

        if not is_login:
            ttk.Label(self.frame, text="Full name").pack(anchor="w")
            ttk.Entry(self.frame, textvariable=self.name).pack(fill="x", pady=(0, 8))

        ttk.Label(self.frame, text="Email").pack(anchor="w")
        ttk.Entry(self.frame, textvariable=self.email).pack(fill="x", pady=(0, 8))

        ttk.Label(self.frame, text="Password").pack(anchor="w")
        ttk.Entry(self.frame, textvariable=self.password, show="*").pack(fill="x", pady=(0, 12))

        ttk.Button(self.frame, text="Login" if is_login else "Create Account",
                   command=self.submit).pack(fill="x", pady=(0, 4))
        ttk.Button(self.frame, text="Switch to register" if is_login else "Switch to login",
                   command=self.toggle_mode).pack(fill="x")

        if self.status.get():
            ttk.Label(self.frame, text=self.status.get(), foreground="#dc2626").pack(pady=(10, 0))

    def toggle_mode(self):
        self.mode.set("register" if self.mode.get() == "login" else "login")
        self.status.set("")
        self.render()

    def submit(self):
        email = self.email.get().strip()
        password = self.password.get()
        if self.mode.get() == "login":
            if not email or not password:
                self.status.set("Please enter your email and password.")
                self.render()
                return
            user, error = db.login_user(email, password)
        else:
            name = self.name.get().strip()
            if not name or not email or not password:
                self.status.set("Please fill in all fields.")
                self.render()
                return
            user, error = db.register_user(name, email, password)
        if error:
            self.status.set(error)
            self.render()
            return
        self.root.destroy()
        main_window(user)


class ReceiptGUI:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.current_user_name = user.get("name", user.get("email", ""))

        self.business_cache = []
        self.customer_cache = []
        self.default_currency = "USD"

        self.refresh_caches()
        settings = db.get_settings(self.user["email"])
        if settings:
            self.default_currency = settings.get("default_currency") or self.default_currency

        self.root.title(f"ReceiptGen - {self.current_user_name}")
        self.root.geometry("1000x700")
        self.root.minsize(880, 580)

        self.build_toolbar()
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)

        self.tab_dashboard = ttk.Frame(self.notebook, padding=16)
        self.tab_receipt = ttk.Frame(self.notebook, padding=16)
        self.tab_receipts = ttk.Frame(self.notebook, padding=16)
        self.tab_businesses = ttk.Frame(self.notebook, padding=16)
        self.tab_customers = ttk.Frame(self.notebook, padding=16)
        self.tab_analytics = ttk.Frame(self.notebook, padding=16)
        self.tab_settings = ttk.Frame(self.notebook, padding=16)

        self.notebook.add(self.tab_dashboard, text="  Dashboard  ")
        self.notebook.add(self.tab_receipt, text="  New Receipt  ")
        self.notebook.add(self.tab_receipts, text="  Receipts  ")
        self.notebook.add(self.tab_businesses, text="  Businesses  ")
        self.notebook.add(self.tab_customers, text="  Customers  ")
        self.notebook.add(self.tab_analytics, text="  Analytics  ")
        self.notebook.add(self.tab_settings, text="  Settings  ")

        self.build_dashboard()
        self.build_receipt_form()
        self.build_receipts()
        self.build_businesses()
        self.build_customers()
        self.build_analytics()
        self.build_settings()

    # ---------- helpers ----------
    def refresh_caches(self):
        self.business_cache = db.list_businesses(self.user["email"])
        self.customer_cache = db.list_customers(self.user["email"])
        if self.business_cache:
            currency = self.business_cache[0].get("currency")
            if currency:
                self.default_currency = currency

    def fmt_amount(self, amount, currency=None):
        currency = currency or self.default_currency
        return f"{amount:,.2f} {currency}".strip()

    def build_toolbar(self):
        bar = ttk.Frame(self.root, padding=(12, 8))
        bar.pack(fill="x")
        ttk.Label(bar, text=f"Welcome, {self.current_user_name}",
                  font=("Segoe UI", 11, "bold")).pack(side="left")
        ttk.Button(bar, text="Logout", command=self.logout).pack(side="right")

    def logout(self):
        self.root.destroy()
        login_root = tk.Tk()
        LoginWindow(login_root)
        login_root.mainloop()

    # ---------- dashboard ----------
    def build_dashboard(self):
        self.dash_header = ttk.Label(self.tab_dashboard, text="Dashboard",
                                     font=("Segoe UI", 18, "bold"))
        self.dash_header.pack(anchor="w")

        stats = db.dashboard_stats(self.user["email"])
        self.dash_stats = ttk.Frame(self.tab_dashboard)
        self.dash_stats.pack(fill="x", pady=12)
        self.render_dashboard()

    def render_dashboard(self):
        for widget in self.dash_stats.winfo_children():
            widget.destroy()
        stats = db.dashboard_stats(self.user["email"])
        cards = [
            ("Businesses", stats["business_count"]),
            ("Customers", stats["customer_count"]),
            ("Receipts", stats["receipt_count"]),
            ("Revenue", self.fmt_amount(stats["total_revenue"])),
        ]
        for i, (label, value) in enumerate(cards):
            card = ttk.Frame(self.dash_stats, relief="groove", padding=14)
            card.grid(row=0, column=i, padx=6, sticky="nsew")
            ttk.Label(card, text=label, font=FONT).pack(anchor="w")
            ttk.Label(card, text=str(value), font=("Segoe UI", 20, "bold")).pack(anchor="w")
        for col in range(len(cards)):
            self.dash_stats.columnconfigure(col, weight=1, uniform="dash")

        for widget in self.tab_dashboard.winfo_children():
            if widget not in (self.dash_header, self.dash_stats):
                widget.destroy()
        recent = db.list_receipts(self.user["email"], limit=5)
        ttk.Label(self.tab_dashboard, text="Recent receipts",
                  font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(14, 4))
        if recent:
            for r in recent:
                row = ttk.Frame(self.tab_dashboard, relief="groove", padding=8)
                row.pack(fill="x", pady=3)
                ttk.Label(row, text=r["receipt_number"], font=("Segoe UI", 10, "bold")).pack(side="left")
                ttk.Label(row, text=f"  {r.get('customer_name') or '-'}  |  "
                                    f"{self.fmt_amount(r['total'], r.get('currency'))}  |  "
                                    f"{r.get('payment_method') or '—'}").pack(side="left")
                ttk.Button(row, text="Open", width=8,
                           command=lambda rid=r["id"]: self.open_receipt_detail(rid)).pack(side="right")
        else:
            ttk.Label(self.tab_dashboard, text="No receipts yet. Create your first one.",
                      foreground="#64748b").pack(anchor="w", pady=8)

    def open_receipt_detail(self, receipt_id):
        receipt = db.get_receipt(self.user["email"], receipt_id)
        if not receipt:
            messagebox.showinfo("Receipt", "Receipt not found.")
            return
        window = tk.Toplevel(self.root)
        window.title(f"Receipt {receipt['receipt_number']}")
        window.geometry("720x520")
        detail = ReceiptDetail(window, receipt, self)
        window.grab_set()

    # ---------- new receipt ----------
    def build_receipt_form(self):
        form = self.tab_receipt
        ttk.Label(form, text="Generate receipt", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(form, text="Fill in the details below. Your receipt is saved as a PDF.",
                  font=FONT).pack(anchor="w", pady=(0, 12))

        details = ttk.LabelFrame(form, text="  Details  ", padding=12)
        details.pack(fill="x")

        row1 = ttk.Frame(details)
        row1.pack(fill="x", pady=3)
        self.business_var = tk.StringVar()
        self.customer_var = tk.StringVar()
        self.payment_var = tk.StringVar(value="")
        self.currency_var = tk.StringVar(value=self.default_currency)
        self.status_var = tk.StringVar(value="draft")

        self.business_combo = ttk.Combobox(row1, textvariable=self.business_var, state="readonly", width=34)
        self.customer_combo = ttk.Combobox(row1, textvariable=self.customer_var, state="readonly", width=34)
        ttk.Label(row1, text="Business").grid(row=0, column=0, sticky="w")
        ttk.Label(row1, text="Customer").grid(row=0, column=1, sticky="w")
        self.business_combo.grid(row=1, column=0, padx=6)
        self.customer_combo.grid(row=1, column=1, padx=6)
        self.business_combo.bind("<<ComboboxSelected>>", self.on_business_selected)

        row2 = ttk.Frame(details)
        row2.pack(fill="x", pady=3)
        ttk.Label(row2, text="Payment").grid(row=0, column=0, sticky="w")
        self.payment_combo = ttk.Combobox(row2, textvariable=self.payment_var, values=PAYMENT_METHODS,
                                          state="readonly", width=16)
        self.payment_combo.grid(row=1, column=0, padx=6, sticky="w")
        ttk.Label(row2, text="Currency").grid(row=0, column=1, sticky="w")
        self.currency_entry = ttk.Entry(row2, textvariable=self.currency_var, width=16)
        self.currency_entry.grid(row=1, column=1, padx=6, sticky="w")
        ttk.Label(row2, text="Status").grid(row=0, column=2, sticky="w")
        self.status_combo = ttk.Combobox(row2, textvariable=self.status_var, values=STATUSES,
                                         state="readonly", width=16)
        self.status_combo.grid(row=1, column=2, padx=6, sticky="w")

        items_frame = ttk.LabelFrame(form, text="  Items  ", padding=12)
        items_frame.pack(fill="both", expand=True, pady=10)
        toolbar = ttk.Frame(items_frame)
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="+ Add item", command=self.add_item).pack(side="left")
        ttk.Label(toolbar, text="   ").pack(side="left")

        columns = ("description", "qty", "price", "total")
        self.items_tree = ttk.Treeview(items_frame, columns=columns, show="headings", height=7)
        self.items_tree.heading("description", text="Description")
        self.items_tree.heading("qty", text="Qty")
        self.items_tree.heading("price", text="Unit Price")
        self.items_tree.heading("total", text="Total")
        self.items_tree.column("description", width=380)
        self.items_tree.column("qty", width=70, anchor="e")
        self.items_tree.column("price", width=100, anchor="e")
        self.items_tree.column("total", width=100, anchor="e")
        self.items_tree.pack(fill="both", expand=True, pady=6)
        self.items_tree.bind("<Double-1>", self.on_item_double_click)

        self.item_edit = None
        self.editing_item_id = None

        entry_bar = ttk.Frame(items_frame)
        entry_bar.pack(fill="x", pady=2)
        self.item_desc = ttk.Entry(entry_bar, width=44)
        self.item_qty = ttk.Entry(entry_bar, width=8)
        self.item_price = ttk.Entry(entry_bar, width=10)
        self.item_desc.grid(row=0, column=0, padx=4)
        self.item_qty.grid(row=0, column=1, padx=4)
        self.item_price.grid(row=0, column=2, padx=4)
        self.item_qty.insert(0, "1")
        self.item_price.insert(0, "0")
        ttk.Button(entry_bar, text="Add", command=self.add_item).grid(row=0, column=3, padx=4)
        ttk.Button(entry_bar, text="Remove", command=self.remove_item).grid(row=0, column=4, padx=4)

        totals_frame = ttk.LabelFrame(form, text="  Totals  ", padding=12)
        totals_frame.pack(fill="x", pady=(0, 10))
        self.discount_var = tk.StringVar(value="0")
        self.tax_var = tk.StringVar(value="0")
        self.notes_var = tk.StringVar()
        ttk.Label(totals_frame, text="Discount").grid(row=0, column=0, padx=6)
        self.discount_entry = ttk.Entry(totals_frame, textvariable=self.discount_var, width=12)
        self.discount_entry.grid(row=1, column=0, padx=6)
        ttk.Label(totals_frame, text="Tax (%)").grid(row=0, column=1, padx=6)
        self.tax_entry = ttk.Entry(totals_frame, textvariable=self.tax_var, width=12)
        self.tax_entry.grid(row=1, column=1, padx=6)
        for var, entry in ((self.discount_var, self.discount_entry), (self.tax_var, self.tax_entry)):
            var.trace_add("write", lambda *_: self.recalc_items())
            entry.bind("<KeyRelease>", lambda *_: self.recalc_items())

        self.grand_total_var = tk.StringVar(value=self.fmt_amount(0.0))
        ttk.Label(totals_frame, text="Grand total").grid(row=0, column=3, columnspan=2, padx=6)
        ttk.Label(totals_frame, textvariable=self.grand_total_var,
                  font=("Segoe UI", 14, "bold")).grid(row=1, column=3, columnspan=2, rowspan=2, padx=6)

        notes_frame = ttk.LabelFrame(form, text="  Notes  ", padding=12)
        notes_frame.pack(fill="x", pady=(0, 10))
        self.notes_text = tk.Text(notes_frame, height=2, font=FONT)
        self.notes_text.pack(fill="x")

        ttk.Button(form, text="Generate receipt", command=self.create_receipt).pack(anchor="e")

    def on_business_selected(self, _event=None):
        index = self.business_combo.current()
        if index >= 0 and index < len(self.business_cache):
            currency = self.business_cache[index].get("currency")
            if currency:
                self.currency_var.set(currency)

    def refresh_business_combo(self):
        self.refresh_caches()
        values = [b["business_name"] for b in self.business_cache]
        self.business_combo["values"] = values
        if values:
            self.business_combo.current(0)
            self.on_business_selected()

    def refresh_customer_combo(self):
        values = [c["name"] for c in self.customer_cache]
        self.customer_combo["values"] = values
        if values:
            self.customer_combo.current(0)

    def add_item(self):
        desc = self.item_desc.get().strip()
        try:
            qty = float(self.item_qty.get() or 0)
            price = float(self.item_price.get() or 0)
        except ValueError:
            messagebox.showwarning("Items", "Qty and unit price must be numbers.")
            return
        if not desc:
            messagebox.showwarning("Items", "Please enter an item description.")
            return
        total = qty * price
        self.items_tree.insert("", "end", values=(desc, qty, price, f"{total:,.2f}"))
        self.destroy_update_button()
        self.editing_item_id = None
        self.item_desc.delete(0, "end")
        self.item_qty.delete(0, "end")
        self.item_qty.insert(0, "1")
        self.item_price.delete(0, "end")
        self.item_price.insert(0, "0")
        self.recalc_items()

    def remove_item(self):
        selected = self.items_tree.selection()
        for item_id in selected:
            self.items_tree.delete(item_id)
        self.recalc_items()

    def on_item_double_click(self, _event=None):
        selected = self.items_tree.selection()
        if not selected:
            return
        values = self.items_tree.item(selected[0], "values")
        self.editing_item_id = selected[0]
        self.item_desc.delete(0, "end")
        self.item_desc.insert(0, values[0])
        self.item_qty.delete(0, "end")
        self.item_qty.insert(0, str(values[1]))
        self.item_price.delete(0, "end")
        self.item_price.insert(0, str(values[2]))
        self.destroy_update_button()
        ttk.Button(self.items_tree.master, text="Update item", command=self.update_item).pack(side="left")

    def destroy_update_button(self):
        for widget in self.items_tree.master.winfo_children():
            if isinstance(widget, ttk.Button) and widget.cget("text") == "Update item":
                widget.destroy()

    def update_item(self):
        if not self.editing_item_id:
            return
        values = self.items_tree.item(self.editing_item_id, "values")
        total = float(self.item_qty.get() or 0) * float(self.item_price.get() or 0)
        self.items_tree.item(self.editing_item_id, values=(self.item_desc.get(), self.item_qty.get(),
                                                           self.item_price.get(), f"{total:,.2f}"))
        self.destroy_update_button()
        self.editing_item_id = None
        self.recalc_items()

    def recalc_items(self):
        subtotal = 0.0
        for item_id in self.items_tree.get_children():
            values = self.items_tree.item(item_id, "values")
            try:
                subtotal += float(values[1]) * float(values[2])
            except (ValueError, IndexError):
                continue
        try:
            discount = float(self.discount_var.get() or 0)
        except ValueError:
            discount = 0.0
        try:
            tax_rate = float(self.tax_var.get() or 0)
        except ValueError:
            tax_rate = 0.0
        after_discount = subtotal - discount
        tax = after_discount * tax_rate / 100.0
        total = after_discount + tax
        self.grand_total_var.set(self.fmt_amount(total))
        return subtotal, discount, tax, total

    def create_receipt(self):
        if self.business_combo.current() < 0 or self.customer_combo.current() < 0:
            messagebox.showwarning("Generate receipt",
                                   "You need a business and a customer. Add them in their tabs first.")
            return
        items = []
        for item_id in self.items_tree.get_children():
            desc, qty, price, _ = self.items_tree.item(item_id, "values")
            items.append({"description": desc, "quantity": float(qty), "price": float(price)})
        if not items:
            messagebox.showwarning("Generate receipt", "Add at least one item.")
            return

        business_id = self.business_cache[self.business_combo.current()]["id"]
        customer_id = self.customer_cache[self.customer_combo.current()]["id"]
        try:
            discount = float(self.discount_var.get() or 0)
            tax_rate = float(self.tax_var.get() or 0)
        except ValueError:
            messagebox.showwarning("Generate receipt", "Discount and tax must be numbers.")
            return

        receipt = db.create_receipt(
            self.user["email"], business_id, customer_id,
            self.payment_var.get() or None,
            self.currency_var.get().strip() or None,
            discount, tax_rate, self.notes_text.get("1.0", "end").strip(),
            self.status_var.get(), items,
        )
        if not receipt:
            messagebox.showerror("Error", "Could not create the receipt.")
            return

        if messagebox.askyesno("PDF", "Receipt saved. Save the PDF now?"):
            self.save_receipt_pdf(receipt)

        self.notes_text.delete("1.0", "end")
        self.discount_var.set("0")
        self.tax_var.set("0")
        for item_id in self.items_tree.get_children():
            self.items_tree.delete(item_id)
        self.recalc_items()
        self.render_dashboard()
        self.render_receipts()
        self.render_analytics()
        messagebox.showinfo("Receipt created",
                            f"{receipt['receipt_number']} saved.\nTotal: {self.fmt_amount(receipt['total'], receipt.get('currency'))}")

    # ---------- receipts ----------
    def build_receipts(self):
        form = self.tab_receipts
        ttk.Label(form, text="Receipts", font=("Segoe UI", 18, "bold")).pack(anchor="w")

        controls = ttk.Frame(form)
        controls.pack(fill="x", pady=8)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.render_receipts())
        ttk.Label(controls, text="Search").pack(side="left")
        ttk.Entry(controls, textvariable=self.search_var, width=24).pack(side="left", padx=6)
        self.status_filter_var = tk.StringVar(value="")
        self.status_filter_combo = ttk.Combobox(controls, textvariable=self.status_filter_var,
                                                values=[""] + STATUSES, state="readonly", width=10)
        self.status_filter_combo.pack(side="left", padx=6)
        self.status_filter_var.trace_add("write", lambda *_: self.render_receipts())
        ttk.Button(controls, text="Refresh", command=self.render_receipts).pack(side="left", padx=4)
        ttk.Button(controls, text="Delete selected", command=self.delete_selected_receipt).pack(side="left")

        columns = ("number", "customer", "business", "date", "total", "status")
        self.receipts_tree = ttk.Treeview(form, columns=columns, show="headings")
        for col, width, anchor in (
            ("number", 130, "w"), ("customer", 160, "w"), ("business", 160, "w"),
            ("date", 110, "w"), ("total", 120, "e"), ("status", 90, "w"),
        ):
            self.receipts_tree.heading(col, text=col.capitalize())
            self.receipts_tree.column(col, width=width, anchor=anchor)
        self.receipts_tree.pack(fill="both", expand=True, pady=6)

        actions = ttk.Frame(form)
        actions.pack(fill="x")
        ttk.Button(actions, text="Open detail", command=self.open_selected_receipt).pack(side="left", padx=4)
        ttk.Button(actions, text="Save PDF", command=self.save_selected_receipt_pdf).pack(side="left", padx=4)
        ttk.Button(actions, text="Open PDF", command=self.open_selected_receipt_pdf).pack(side="left", padx=4)
        self.receipts_map = {}
        self.render_receipts()

    def render_receipts(self, search=None, status=None):
        if search is None:
            search = self.search_var.get()
        if status is None:
            status = self.status_filter_var.get()
        for item in self.receipts_tree.get_children():
            self.receipts_tree.delete(item)
        self.receipts_map.clear()
        for receipt in db.list_receipts(self.user["email"], search, status):
            item_id = self.receipts_tree.insert(
                "", "end",
                values=(receipt["receipt_number"], receipt.get("customer_name") or "-",
                        receipt.get("business_name") or "-", receipt.get("issue_date"),
                        self.fmt_amount(receipt["total"], receipt.get("currency")),
                        receipt.get("status")),
            )
            self.receipts_map[item_id] = receipt["id"]

    def selected_receipt_id(self):
        selected = self.receipts_tree.selection()
        if not selected:
            messagebox.showinfo("Receipts", "Select a receipt first.")
            return None
        return self.receipts_map.get(selected[0])

    def open_selected_receipt(self):
        receipt_id = self.selected_receipt_id()
        if receipt_id:
            self.open_receipt_detail(receipt_id)

    def get_selected_receipt(self):
        receipt_id = self.selected_receipt_id()
        if not receipt_id:
            return None
        receipt = db.get_receipt(self.user["email"], receipt_id)
        if not receipt:
            messagebox.showerror("Error", "Receipt not found.")
            return None
        return receipt

    def save_selected_receipt_pdf(self):
        receipt = self.get_selected_receipt()
        if receipt:
            self.save_receipt_pdf(receipt)
            self.render_receipts()

    def open_selected_receipt_pdf(self):
        receipt = self.get_selected_receipt()
        if not receipt:
            return
        business = next((b for b in self.business_cache if b["id"] == receipt["business_id"]), None)
        customer = next((c for c in self.customer_cache if c["id"] == receipt["customer_id"]), None)
        try:
            pdf_path = os.path.join(BASE_DIR, f"{receipt['receipt_number']}.pdf")
            pdf_utils.write_receipt_pdf(pdf_path, receipt, business, customer)
            pdf_utils.open_with_default(pdf_path)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("PDF", f"Could not open PDF:\n{exc}")

    def save_receipt_pdf(self, receipt, business=None, customer=None):
        if business is None:
            business = next((b for b in self.business_cache if b["id"] == receipt["business_id"]), None)
        if customer is None:
            customer = next((c for c in self.customer_cache if c["id"] == receipt["customer_id"]), None)
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf", initialfile=f"{receipt['receipt_number']}.pdf",
            filetypes=[("PDF files", "*.pdf")],
        )
        if not path:
            return None
        try:
            pdf_utils.write_receipt_pdf(path, receipt, business, customer)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("PDF", f"Could not save PDF:\n{exc}")
            return None
        messagebox.showinfo("PDF", f"PDF saved to:\n{path}")
        return path

    def delete_selected_receipt(self):
        receipt_id = self.selected_receipt_id()
        if not receipt_id:
            return
        if not messagebox.askyesno("Delete", "Delete this receipt permanently?"):
            return
        db.delete_receipt(self.user["email"], receipt_id)
        self.render_receipts()
        self.render_dashboard()
        self.render_analytics()

    # ---------- businesses ----------
    def build_businesses(self):
        form = self.tab_businesses
        ttk.Label(form, text="Businesses", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(form, text="Add and manage the businesses that issue receipts.",
                  font=FONT).pack(anchor="w", pady=(0, 10))

        columns = ("name", "currency", "phone", "email")
        self.businesses_tree = ttk.Treeview(form, columns=columns, show="headings")
        for col, width in (("name", 220), ("currency", 90), ("phone", 140), ("email", 220)):
            self.businesses_tree.heading(col, text=col.capitalize())
            self.businesses_tree.column(col, width=width)
        self.businesses_tree.pack(fill="both", expand=True, pady=6)

        add_frame = ttk.LabelFrame(form, text="  Add business  ", padding=12)
        add_frame.pack(fill="x", pady=6)
        self.business_vars = {}
        for row, (key, label) in enumerate(BUSINESS_FIELDS):
            ttk.Label(add_frame, text=label).grid(row=row % 2, column=(row // 2) * 2, sticky="w", padx=(0, 6))
            var = tk.StringVar()
            self.business_vars[key] = var
            ttk.Entry(add_frame, textvariable=var, width=34).grid(row=row % 2, column=(row // 2) * 2 + 1, padx=6, pady=3)

        ttk.Button(add_frame, text="Add business", command=self.add_business).grid(row=2, column=0, pady=8)
        ttk.Button(add_frame, text="Delete selected", command=self.delete_business).grid(row=2, column=1, pady=8)
        self.render_businesses()

    def render_businesses(self):
        for item in self.businesses_tree.get_children():
            self.businesses_tree.delete(item)
        for b in db.list_businesses(self.user["email"]):
            self.businesses_tree.insert("", "end", iid=str(b["id"]),
                                        values=(b.get("business_name"), b.get("currency") or "-",
                                                b.get("phone") or "-", b.get("email") or "-"))

    def add_business(self):
        data = {key: var.get().strip() for key, var in self.business_vars.items()}
        if not data["business_name"]:
            messagebox.showwarning("Business", "Business name is required.")
            return
        db.create_business(self.user["email"], data)
        for var in self.business_vars.values():
            var.set("")
        self.refresh_caches()
        self.refresh_business_combo()
        self.render_businesses()
        self.render_dashboard()

    def delete_business(self):
        selected = self.businesses_tree.selection()
        if not selected:
            messagebox.showinfo("Businesses", "Select a business first.")
            return
        business_id = int(selected[0])
        if not messagebox.askyesno("Delete", "Delete this business?"):
            return
        db.delete_business(self.user["email"], business_id)
        self.refresh_caches()
        self.refresh_business_combo()
        self.render_businesses()
        self.render_dashboard()

    # ---------- customers ----------
    def build_customers(self):
        form = self.tab_customers
        ttk.Label(form, text="Customers", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(form, text="Add and manage the people or companies you bill.",
                  font=FONT).pack(anchor="w", pady=(0, 10))

        columns = ("name", "email", "phone", "address")
        self.customers_tree = ttk.Treeview(form, columns=columns, show="headings")
        for col, width in (("name", 200), ("email", 220), ("phone", 140), ("address", 260)):
            self.customers_tree.heading(col, text=col.capitalize())
            self.customers_tree.column(col, width=width)
        self.customers_tree.pack(fill="both", expand=True, pady=6)

        add_frame = ttk.LabelFrame(form, text="  Add customer  ", padding=12)
        add_frame.pack(fill="x", pady=6)
        self.customer_vars = {}
        for row, (key, label) in enumerate(CUSTOMER_FIELDS):
            ttk.Label(add_frame, text=label).grid(row=row % 2, column=(row // 2) * 2, sticky="w", padx=(0, 6))
            var = tk.StringVar()
            self.customer_vars[key] = var
            ttk.Entry(add_frame, textvariable=var, width=34).grid(row=row % 2, column=(row // 2) * 2 + 1, padx=6, pady=3)

        ttk.Button(add_frame, text="Add customer", command=self.add_customer).grid(row=2, column=0, pady=8)
        ttk.Button(add_frame, text="Delete selected", command=self.delete_customer).grid(row=2, column=1, pady=8)
        self.render_customers()

    def render_customers(self):
        for item in self.customers_tree.get_children():
            self.customers_tree.delete(item)
        for c in db.list_customers(self.user["email"]):
            self.customers_tree.insert("", "end", iid=str(c["id"]),
                                       values=(c.get("name"), c.get("email") or "-",
                                               c.get("phone") or "-", c.get("address") or "-"))

    def add_customer(self):
        data = {key: var.get().strip() for key, var in self.customer_vars.items()}
        if not data["name"]:
            messagebox.showwarning("Customer", "Name is required.")
            return
        db.create_customer(self.user["email"], data)
        for var in self.customer_vars.values():
            var.set("")
        self.refresh_caches()
        self.refresh_customer_combo()
        self.render_customers()
        self.render_dashboard()

    def delete_customer(self):
        selected = self.customers_tree.selection()
        if not selected:
            messagebox.showinfo("Customers", "Select a customer first.")
            return
        customer_id = int(selected[0])
        if not messagebox.askyesno("Delete", "Delete this customer?"):
            return
        db.delete_customer(self.user["email"], customer_id)
        self.refresh_caches()
        self.refresh_customer_combo()
        self.render_customers()
        self.render_dashboard()

    # ---------- analytics ----------
    def build_analytics(self):
        form = self.tab_analytics
        ttk.Label(form, text="Analytics", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        self.analytics_frame = ttk.Frame(form)
        self.analytics_frame.pack(fill="both", expand=True, pady=14)
        self.render_analytics()

    def render_analytics(self):
        for widget in self.analytics_frame.winfo_children():
            widget.destroy()
        data = db.analytics(self.user["email"])
        labels = [
            ("Receipts issued", str(data["receipt_count"])),
            ("Total revenue", self.fmt_amount(data["total_revenue"])),
            ("Average receipt", self.fmt_amount(data["average_receipt"])),
        ]
        for i, (label, value) in enumerate(labels):
            card = ttk.Frame(self.analytics_frame, relief="groove", padding=16)
            card.grid(row=0, column=i, padx=8, sticky="nsew")
            ttk.Label(card, text=label, font=FONT).pack(anchor="w")
            ttk.Label(card, text=value, font=("Segoe UI", 18, "bold")).pack(anchor="w", pady=6)
        for col in range(len(labels)):
            self.analytics_frame.columnconfigure(col, weight=1)

    # ---------- settings ----------
    def build_settings(self):
        form = self.tab_settings
        ttk.Label(form, text="Settings", font=("Segoe UI", 18, "bold")).pack(anchor="w")

        settings = db.get_settings(self.user["email"]) or {}
        frame = ttk.LabelFrame(form, text="  Preferences  ", padding=16)
        frame.pack(fill="x", pady=14)

        self.theme_var = tk.StringVar(value=settings.get("theme") or "classic")
        self.currency_setting_var = tk.StringVar(value=settings.get("default_currency") or self.default_currency)
        self.display_name_var = tk.StringVar(value=settings.get("display_name") or "")

        ttk.Label(frame, text="Theme").grid(row=0, column=0, sticky="w", pady=4)
        theme_combo = ttk.Combobox(frame, textvariable=self.theme_var, values=THEMES, state="readonly", width=20)
        theme_combo.grid(row=0, column=1, sticky="w", padx=8)

        ttk.Label(frame, text="Default currency").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Combobox(frame, textvariable=self.currency_setting_var, values=CURRENCIES,
                     state="readonly", width=20).grid(row=1, column=1, sticky="w", padx=8)

        ttk.Label(frame, text="Display name").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.display_name_var, width=24).grid(row=2, column=1, sticky="w", padx=8)

        ttk.Button(frame, text="Save settings", command=self.save_settings).grid(row=3, column=0, columnspan=2, pady=10)

    def save_settings(self):
        db.save_settings(self.user["email"], self.theme_var.get(),
                         self.currency_setting_var.get() or "USD", self.display_name_var.get().strip())
        self.default_currency = self.currency_setting_var.get() or "USD"
        self.currency_var.set(self.default_currency)
        messagebox.showinfo("Settings", "Settings saved.")


class ReceiptDetail:
    def __init__(self, window, receipt, parent):
        self.window = window
        self.receipt = receipt
        self.parent = parent

        ttk.Label(window, text=f"Receipt {receipt['receipt_number']}",
                  font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=16, pady=(16, 8))

        info = ttk.Frame(window, padding=16)
        info.pack(fill="x")
        rows = [
            ("Date", receipt.get("issue_date")),
            ("Customer", receipt.get("customer_name") or "-"),
            ("Business", receipt.get("business_name") or "-"),
            ("Payment", receipt.get("payment_method") or "-"),
            ("Status", receipt.get("status")),
            ("Total", parent.fmt_amount(receipt["total"], receipt.get("currency"))),
        ]
        for i, (label, value) in enumerate(rows):
            ttk.Label(info, text=f"{label}:", font=("Segoe UI", 10, "bold")).grid(row=i // 2, column=(i % 2) * 2, sticky="w", padx=(0, 6), pady=3)
            ttk.Label(info, text=str(value)).grid(row=i // 2, column=(i % 2) * 2 + 1, sticky="w", padx=6, pady=3)

        items = ttk.Frame(window, padding=16)
        items.pack(fill="both", expand=True)
        columns = ("description", "qty", "price", "total")
        tree = ttk.Treeview(items, columns=columns, show="headings", height=8)
        for col, width in (("description", 300), ("qty", 60), ("price", 100), ("total", 120)):
            tree.heading(col, text=col.capitalize())
            tree.column(col, width=width, anchor="e")
        tree.column("description", width=300, anchor="w")
        tree.pack(fill="both", expand=True)
        for item in receipt.get("items") or []:
            tree.insert("", "end", values=(item.get("description"), item.get("quantity"),
                                           f"{item.get('price', 0):,.2f}",
                                           f"{item.get('total', 0):,.2f}"))

        if receipt.get("notes"):
            notes = receipt["notes"]
        else:
            notes = ""
        ttk.Label(window, text="Notes: " + notes, wraplength=520,
                  font=("Segoe UI", 10)).pack(anchor="w", padx=16)

        actions = ttk.Frame(window, padding=16)
        actions.pack(fill="x")
        ttk.Button(actions, text="Save PDF", command=self.save_pdf).pack(side="left", padx=4)
        ttk.Button(actions, text="Open PDF", command=self.open_pdf).pack(side="left", padx=4)
        ttk.Button(actions, text="Close", command=window.destroy).pack(side="right")

    def save_pdf(self):
        self.parent.save_receipt_pdf(self.receipt)

    def open_pdf(self):
        business = next((b for b in self.parent.business_cache if b["id"] == self.receipt["business_id"]), None)
        customer = next((c for c in self.parent.customer_cache if c["id"] == self.receipt["customer_id"]), None)
        try:
            pdf_path = os.path.join(BASE_DIR, f"{self.receipt['receipt_number']}.pdf")
            pdf_utils.write_receipt_pdf(pdf_path, self.receipt, business, customer)
            pdf_utils.open_with_default(pdf_path)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("PDF", f"Could not open PDF:\n{exc}")


def main_window(user):
    root = tk.Tk()
    app = ReceiptGUI(root, user)
    root.mainloop()


def main():
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()