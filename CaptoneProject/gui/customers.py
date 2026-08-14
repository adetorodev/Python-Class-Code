"""
Customers page for BizManager Pro.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from gui import theme
from services.sales_service import SalesService


class CustomersPage(tk.Frame):
    """Customer management: add, edit, delete and view history."""

    def __init__(self, parent, db, role):
        super().__init__(parent, bg=theme.BG)
        self.db = db
        self.service = SalesService(db)
        self._build()
        self.refresh()

    def _build(self):
        header = tk.Frame(self, bg=theme.BG)
        header.pack(fill="x", padx=16, pady=(14, 6))
        theme.label(header, "👥 Customers", font=theme.FONT_TITLE,
                    fg=theme.TEXT, bg=theme.BG).pack(side="left")

        self.search = theme.entry(header, "Search customers...", width=22)
        self.search.pack(side="right")
        self.search.bind("<KeyRelease>", lambda e: self.refresh())

        bar = tk.Frame(self, bg=theme.BG)
        bar.pack(fill="x", padx=16, pady=(0, 8))
        theme.button(bar, "＋ Add Customer", self.open_add, color=theme.GREEN).pack(side="left", padx=(0, 6))
        theme.ghost_button(bar, "✎ Edit", self.open_edit, color=theme.BLUE).pack(side="left", padx=(0, 6))
        theme.ghost_button(bar, "🗑 Delete", self.delete_selected, color=theme.RED).pack(side="left", padx=(0, 6))
        theme.ghost_button(bar, "🛒 Purchase History", self.show_history, color=theme.AMBER).pack(side="left", padx=(0, 6))

        table_frame = theme.card(self)
        table_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.tree = ttk.Treeview(table_frame, columns=("id", "name", "phone", "email"),
                                 show="headings", selectmode="browse")
        for col, (text, width) in {
            "id": ("ID", 60), "name": ("Name", 220), "phone": ("Phone", 160),
            "email": ("Email", 240),
        }.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y", pady=10)
        self.tree.bind("<Double-1>", lambda e: self.open_edit())

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        term = self.search.get().strip().lower()
        customers = self.service.all_customers()
        if term:
            customers = [c for c in customers
                         if term in c["name"].lower() or term in (c["phone"] or "").lower()]
        for c in customers:
            self.tree.insert("", "end", iid=str(c["id"]),
                             values=(c["id"], c["name"], c["phone"] or "-", c["email"] or "-"))

    def selected(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.service.get_customer(int(sel[0]))

    def open_add(self):
        CustomerDialog(self, self.service, None)

    def open_edit(self):
        customer = self.selected()
        if not customer:
            messagebox.showinfo("Edit", "Select a customer first.")
            return
        CustomerDialog(self, self.service, customer)

    def delete_selected(self):
        customer = self.selected()
        if not customer:
            messagebox.showinfo("Delete", "Select a customer first.")
            return
        if messagebox.askyesno("Delete", f"Delete customer '{customer['name']}'?"):
            self.service.delete_customer(customer["id"])
            self.refresh()

    def show_history(self):
        customer = self.selected()
        if not customer:
            messagebox.showinfo("History", "Select a customer first.")
            return
        HistoryDialog(self, self.service, customer)


class CustomerDialog(tk.Toplevel):
    """Add / edit customer."""

    def __init__(self, parent, service, customer):
        super().__init__(parent)
        self.service = service
        self.customer = customer
        self.title("Edit Customer" if customer else "Add Customer")
        self.configure(bg=theme.CARD)
        self.geometry("340x300")
        self.transient(parent.winfo_toplevel())
        self.grab_set()

        pad = tk.Frame(self, bg=theme.CARD)
        pad.pack(fill="both", expand=True, padx=20, pady=16)

        theme.label(pad, "Customer details", font=theme.FONT_HEAD, fg=theme.TEXT, bg=theme.CARD).pack(anchor="w", pady=(0, 8))

        def field(label_text, holder, show=None):
            theme.label(pad, label_text, font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.CARD).pack(anchor="w", pady=(8, 2))
            box = theme.entry(pad, holder, show=show)
            box.pack(fill="x")
            return box

        self.name = field("Name", "Full name")
        self.phone = field("Phone", "Phone number")
        self.email = field("Email", "Email")

        if customer:
            self.name.insert(0, customer["name"])
            self.phone.insert(0, customer["phone"] or "")
            self.email.insert(0, customer["email"] or "")

        row = tk.Frame(pad, bg=theme.CARD)
        row.pack(pady=(20, 0))
        theme.button(row, "Save", self.save, color=theme.GREEN).pack(side="left", padx=6)
        theme.ghost_button(row, "Cancel", self.destroy, color=theme.MUTED).pack(side="left", padx=6)

    def save(self):
        name = self.name.get().strip()
        if not name:
            messagebox.showerror("Error", "Name required.", parent=self)
            return
        if self.customer:
            self.service.update_customer(self.customer["id"], name, self.phone.get(), self.email.get())
        else:
            self.service.add_customer(name, self.phone.get(), self.email.get())
        self.destroy()
        self.master.refresh()


class HistoryDialog(tk.Toplevel):
    """Show purchase history for a customer."""

    def __init__(self, parent, service, customer):
        super().__init__(parent)
        self.service = service
        self.title(f"Purchase History - {customer['name']}")
        self.configure(bg=theme.CARD)
        self.geometry("520x360")
        self.transient(parent.winfo_toplevel())
        self.grab_set()

        pad = tk.Frame(self, bg=theme.CARD)
        pad.pack(fill="both", expand=True, padx=12, pady=12)

        theme.label(pad, f"Purchase history for {customer['name']}",
                    font=theme.FONT_HEAD, fg=theme.TEXT, bg=theme.CARD).pack(anchor="w", pady=(0, 8))

        tree = ttk.Treeview(pad, columns=("id", "date", "total"), show="headings")
        for col, (text, width) in {"id": ("Invoice", 80), "date": ("Date", 200),
                                   "total": ("Total ($)", 120)}.items():
            tree.heading(col, text=text)
            tree.column(col, width=width, anchor="center")
        tree.pack(fill="both", expand=True)

        total_purchases = 0
        for sale in self.service.customer_purchases(customer["id"]):
            tree.insert("", "end", values=(f"#{sale['id']:06d}", sale["date"], f"{sale['total']:.2f}"))
            total_purchases += sale["total"]

        theme.label(pad, f"Total spent: ${total_purchases:.2f}", font=theme.FONT_HEAD,
                    fg=theme.GREEN, bg=theme.CARD).pack(anchor="e", pady=(10, 0))
        theme.ghost_button(pad, "Close", self.destroy, color=theme.MUTED).pack(pady=(10, 0))