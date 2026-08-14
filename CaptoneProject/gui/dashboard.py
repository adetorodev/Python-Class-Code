"""
Main dashboard window for BizManager Pro.

Left sidebar navigation + stat overview + embeddable pages.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from gui import theme
from gui.theme import configure_ttk
from gui.products import ProductsPage
from gui.customers import CustomersPage
from gui.sales import SalesPage
from gui.reports import ReportsPage
from services.inventory_service import InventoryService
from services.sales_service import SalesService
from services.report_service import ReportService


NAV = [
    ("🏠  Dashboard", "home"),
    ("🛒  Point of Sale", "sales"),
    ("📦  Products", "products"),
    ("👥  Customers", "customers"),
    ("📊  Reports", "reports"),
]


class Dashboard(tk.Tk):
    """Main application window after login."""

    def __init__(self, db, user):
        super().__init__()
        self.db = db
        self.user = user
        self.inventory = InventoryService(db)
        self.sales = SalesService(db)
        self.report = ReportService(db)

        self.title("BizManager Pro - Business Management System")
        self.configure(bg=theme.BG)
        self.geometry("1150x720")
        self.minsize(980, 620)
        configure_ttk(self)

        self._build()
        self.show_home()

    # ---------- layout ----------

    def _build(self):
        # Top bar
        top = tk.Frame(self, bg=theme.PRIMARY, height=56)
        top.pack(fill="x")
        theme.label(top, "BizManager Pro", font=(theme.FONT, 16, "bold"),
                    fg="#ffffff", bg=theme.PRIMARY).pack(side="left", padx=18)
        theme.label(top, f"Logged in as {self.user['username']} ({self.user['role']})",
                    font=(theme.FONT, 10), fg="#e0e7ff", bg=theme.PRIMARY).pack(side="right", padx=18)
        theme.ghost_button(top, "Logout", self.logout, color="#ffffff").pack(side="right", padx=(0, 18), pady=8)

        body = tk.Frame(self, bg=theme.BG)
        body.pack(fill="both", expand=True)

        # Sidebar
        side = tk.Frame(body, bg=theme.CARD, width=190)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        self.nav_buttons = {}
        for text, key in NAV:
            btn = tk.Button(
                side,
                text=text,
                font=theme.FONT_BODY,
                bg=theme.CARD,
                fg=theme.MUTED,
                activebackground=theme.CARD_ALT,
                activeforeground=theme.TEXT,
                relief="flat",
                bd=0,
                anchor="w",
                padx=18,
                pady=12,
                cursor="hand2",
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(fill="x")
            self.nav_buttons[key] = btn

        # Users management (admin only)
        if self.user["role"] == "Admin":
            theme.label(side, "ADMIN", font=theme.FONT_SMALL, fg=theme.MUTED,
                        bg=theme.CARD).pack(anchor="w", padx=18, pady=(14, 4))
            btn = tk.Button(side, text="👤  Users", font=theme.FONT_BODY, bg=theme.CARD,
                            fg=theme.MUTED, activebackground=theme.CARD_ALT, activeforeground=theme.TEXT,
                            relief="flat", bd=0, anchor="w", padx=18, pady=12, cursor="hand2",
                            command=self.open_users)
            btn.pack(fill="x")
            self.users_btn = btn

        theme.label(side, f"v1.0\n© BizManager Pro", font=theme.FONT_SMALL, fg=theme.MUTED,
                    bg=theme.CARD).pack(side="bottom", pady=12)

        # Content area
        self.content = tk.Frame(body, bg=theme.BG)
        self.content.pack(side="left", fill="both", expand=True)

        self._highlight("home")

    def _highlight(self, key):
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.config(bg=theme.CARD_ALT, fg=theme.PRIMARY, font=(theme.FONT, 11, "bold"))
            else:
                btn.config(bg=theme.CARD, fg=theme.MUTED, font=theme.FONT_BODY)

    # ---------- navigation ----------

    def navigate(self, key):
        self._clear_content()
        self._highlight(key)
        if key == "home":
            self.show_home()
        elif key == "products":
            ProductsPage(self.content, self.db, self.user["role"]).pack(fill="both", expand=True)
        elif key == "customers":
            CustomersPage(self.content, self.db, self.user["role"]).pack(fill="both", expand=True)
        elif key == "sales":
            SalesPage(self.content, self.db, self.user).pack(fill="both", expand=True)
        elif key == "reports":
            ReportsPage(self.content, self.db, self.user["role"]).pack(fill="both", expand=True)

    def _clear_content(self):
        for child in self.content.winfo_children():
            child.destroy()

    # ---------- home ----------

    def show_home(self):
        self._clear_content()
        home = tk.Frame(self.content, bg=theme.BG)
        home.pack(fill="both", expand=True)

        theme.label(home, f"Welcome, {self.user['username']}! 👋",
                    font=theme.FONT_TITLE, fg=theme.TEXT, bg=theme.BG).pack(anchor="w", padx=20, pady=(18, 4))
        theme.label(home, "Here is your business at a glance.",
                    font=theme.FONT_BODY, fg=theme.MUTED, bg=theme.BG).pack(anchor="w", padx=20, pady=(0, 16))

        stats = self.report.stats(self.inventory, self.sales)

        cards = tk.Frame(home, bg=theme.BG)
        cards.pack(fill="x", padx=20)

        def add_stat(text, color):
            card = theme.stat_card(cards, text, color)
            card.pack(side="left", fill="both", expand=True, padx=6)
            return card

        card_products = add_stat("Products in Stock", theme.BLUE)
        card_customers = add_stat("Customers", theme.PINK)
        card_today = add_stat("Today's Sales ($)", theme.GREEN)
        card_orders = add_stat("Today's Orders", theme.CYAN)
        card_low = add_stat("Low Stock Alerts", theme.AMBER)

        card_products.value_label.config(text=str(stats["products"]))
        card_customers.value_label.config(text=str(stats["customers"]))
        card_today.value_label.config(text=f"{stats['today_sales']:.2f}")
        card_orders.value_label.config(text=str(stats["today_orders"]))
        card_low.value_label.config(text=str(stats["low_stock"]))

        # Low stock panel
        low_card = theme.card(home)
        low_card.pack(fill="both", expand=True, padx=20, pady=(16, 18))
        theme.label(low_card, "⚠ Low Stock Alerts", font=theme.FONT_HEAD,
                    fg=theme.AMBER, bg=theme.CARD).pack(anchor="w", padx=14, pady=(12, 4))

        low = self.inventory.low_stock()
        if not low:
            theme.label(low_card, "All stock levels are healthy. ✔",
                        font=theme.FONT_BODY, fg=theme.GREEN, bg=theme.CARD).pack(anchor="w", padx=14, pady=(4, 12))
            return

        tree = ttk.Treeview(low_card, columns=("name", "category", "qty"), show="headings")
        for col, (text, width) in {"name": ("Product", 200), "category": ("Category", 140),
                                   "qty": ("Stock", 80)}.items():
            tree.heading(col, text=text)
            tree.column(col, width=width, anchor="center")
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        for p in low:
            tree.insert("", "end", values=(p["name"], p["category_name"] or "-", p["quantity"]))

        theme.button(home, "Go to Point of Sale →", lambda: self.navigate("sales"),
                     color=theme.PRIMARY).pack(side="bottom", anchor="e", padx=20, pady=(0, 14))

    # ---------- users (admin) ----------

    def open_users(self):
        self._clear_content()
        self._highlight("users")
        page = tk.Frame(self.content, bg=theme.BG)
        page.pack(fill="both", expand=True)

        theme.label(page, "👤 User Management", font=theme.FONT_TITLE,
                    fg=theme.TEXT, bg=theme.BG).pack(anchor="w", padx=20, pady=(18, 10))

        bar = tk.Frame(page, bg=theme.BG)
        bar.pack(fill="x", padx=20)
        theme.button(bar, "＋ Add User", lambda: self._add_user(page), color=theme.GREEN).pack(side="left", padx=(0, 6))
        theme.ghost_button(bar, "🔑 Reset Password", lambda: self._reset_password(tree), color=theme.AMBER).pack(side="left")
        theme.ghost_button(bar, "🗑 Delete", lambda: self._delete_user(tree), color=theme.RED).pack(side="left", padx=(6, 0))

        tree = ttk.Treeview(page, columns=("id", "username", "role"), show="headings")
        for col, (text, width) in {"id": ("ID", 80), "username": ("Username", 220),
                                   "role": ("Role", 120)}.items():
            tree.heading(col, text=text)
            tree.column(col, width=width, anchor="center")
        tree.pack(fill="both", expand=True, padx=20, pady=(10, 18))

        from services.auth_service import AuthService
        auth = AuthService(self.db)
        for u in auth.all_users():
            tree.insert("", "end", values=(u["id"], u["username"], u["role"]))

    def _add_user(self, page):
        from gui.theme import entry, button, label, card, ghost_button, TEXT, MUTED, CARD, GREEN, PRIMARY
        from services.auth_service import AuthService
        import tkinter as tk
        from tkinter import ttk, messagebox

        dlg = tk.Toplevel(page)
        dlg.title("Add User")
        dlg.configure(bg=CARD)
        dlg.geometry("320x280")
        dlg.transient(self)
        dlg.grab_set()

        pad = tk.Frame(dlg, bg=CARD)
        pad.pack(fill="both", expand=True, padx=20, pady=16)
        label(pad, "New user", font=theme.FONT_HEAD, fg=TEXT, bg=CARD).pack(anchor="w", pady=(0, 10))

        username = entry(pad, "Username")
        username.pack(fill="x", pady=4)
        password = entry(pad, "Password", show="*")
        password.pack(fill="x", pady=4)
        role_var = tk.StringVar(value="Staff")
        role = ttk.Combobox(pad, textvariable=role_var, values=["Staff", "Admin"], state="readonly")
        role.pack(fill="x", pady=4)

        auth = AuthService(self.db)
        def save():
            try:
                auth.register(username.get(), password.get(), role_var.get())
            except ValueError as e:
                messagebox.showerror("Error", str(e), parent=dlg)
                return
            dlg.destroy()
            self.open_users()

        row = tk.Frame(pad, bg=CARD)
        row.pack(pady=(14, 0))
        button(row, "Save", save, color=GREEN).pack(side="left", padx=6)
        ghost_button(row, "Cancel", dlg.destroy, color=MUTED).pack(side="left", padx=6)

    def _reset_password(self, tree):
        from services.auth_service import AuthService
        from tkinter import messagebox
        sel = tree.selection()
        if not sel:
            messagebox.showinfo("Reset", "Select a user.")
            return
        user_id = int(tree.item(sel[0])["values"][0])
        AuthService(self.db).change_password(user_id, "newpass123")
        messagebox.showinfo("Reset", "Password reset to: newpass123")

    def _delete_user(self, tree):
        from services.auth_service import AuthService
        from tkinter import messagebox
        sel = tree.selection()
        if not sel:
            messagebox.showinfo("Delete", "Select a user.")
            return
        values = tree.item(sel[0])["values"]
        if values[1] == self.user["username"]:
            messagebox.showwarning("Delete", "You cannot delete the current user.")
            return
        if messagebox.askyesno("Delete", f"Delete user '{values[1]}'?"):
            AuthService(self.db).delete_user(int(values[0]))
            self.open_users()

    # ---------- logout ----------

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to log out?"):
            self.destroy()