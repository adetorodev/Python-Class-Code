"""
Beautiful coloured receipt window for BizManager Pro.

Displays a styled, printer-friendly receipt and offers PDF + TXT export.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox

from gui import theme
from reports.invoice_generator import create_invoice


class ReceiptWindow(tk.Toplevel):
    """Shows a colourful receipt after checkout."""

    def __init__(self, parent, db, sale, items):
        super().__init__(parent)
        self.db = db
        self.sale = sale
        self.items = items
        self.title(f"Receipt - Invoice #{sale['id']:06d}")
        self.configure(bg=theme.BG)
        self.geometry("420x640")
        self.transient(parent.winfo_toplevel())

        self._build()

    def _build(self):
        pad = tk.Frame(self, bg=theme.BG)
        pad.pack(fill="both", expand=True, padx=16, pady=14)

        # Receipt "paper"
        paper = tk.Frame(pad, bg="#ffffff", highlightbackground="#cbd5e1", highlightthickness=1)
        paper.pack(fill="both", expand=True)

        self.text = tk.Text(
            paper,
            bg="#ffffff",
            fg="#1e293b",
            relief="flat",
            borderwidth=0,
            padx=20,
            pady=16,
            font=("Courier New", 11),
            state="disabled",
            wrap="word",
        )
        self.text.pack(fill="both", expand=True)
        self._render()

        # Buttons
        row = tk.Frame(pad, bg=theme.BG)
        row.pack(fill="x", pady=(12, 0))
        theme.button(row, "🖨 Save PDF Invoice", self.export_pdf, color=theme.PRIMARY).pack(side="left", padx=(0, 6))
        theme.button(row, "📄 Save as TXT", self.export_txt, color=theme.GREEN).pack(side="left", padx=(0, 6))
        theme.ghost_button(row, "Close", self.destroy, color=theme.MUTED).pack(side="right")

    # ---------- render ----------

    def _render(self):
        t = self.text
        t.configure(state="normal")
        t.delete("1.0", tk.END)

        width = 32

        def line():
            t.insert(tk.END, "=" * width + "\n", "muted")

        def center(text, tag="head"):
            t.insert(tk.END, text.center(width) + "\n", tag)

        # Brand band
        center("BizManager Pro", "brand")
        center("Point of Sale", "subbrand")
        t.insert(tk.END, "\n")

        # Invoice meta
        t.insert(tk.END, f"Invoice : #{self.sale['id']:06d}\n", "info")
        t.insert(tk.END, f"Date    : {self.sale['date']}\n", "info")
        t.insert(tk.END, f"Cashier : {self.sale['username']}\n", "info")
        t.insert(tk.END, f"Customer: {self.sale['customer_name'] or 'Walk-in Customer'}\n", "info")
        line()
        t.insert(tk.END, "\n")

        # Items
        for i, item in enumerate(self.items, 1):
            name = item["product_name"]
            qty = item["quantity"]
            price = item["price"]
            sub = qty * price
            t.insert(tk.END, f"{name}\n", "item")
            t.insert(tk.END, f"   {qty:>3}  x  ${price:<7.2f}  ${sub:>7.2f}\n", "muted")
        line()
        t.insert(tk.END, "\n")

        # Totals
        total = self.sale["total"]
        tax = round(total * 0.16, 2)
        subtotal = round(total - tax, 2)
        t.insert(tk.END, f"{'Subtotal':<14}{'':>8}${subtotal:>8.2f}\n", "info")
        t.insert(tk.END, f"{'VAT (16%)':<14}{'':>8}${tax:>8.2f}\n", "info")
        t.insert(tk.END, f"{'TOTAL':<14}{'':>8}", "total")
        t.insert(tk.END, f"${total:>8.2f}\n", "total")
        t.insert(tk.END, "\n")

        # Footer
        center("Thank you for your purchase!", "subbrand")
        center("Have a great day", "muted")
        t.insert(tk.END, "\n")
        t.insert(tk.END, "Powered by BizManager Pro", "muted")

        # Tags / colours
        t.tag_configure("brand", foreground="#4f46e5", font=("Courier New", 16, "bold"))
        t.tag_configure("subbrand", foreground="#f59e0b", font=("Courier New", 10, "bold"))
        t.tag_configure("info", foreground="#334155", font=("Courier New", 10))
        t.tag_configure("muted", foreground="#94a3b8", font=("Courier New", 10))
        t.tag_configure("item", foreground="#0f172a", font=("Courier New", 11, "bold"))
        t.tag_configure("total", foreground="#16a34a", font=("Courier New", 13, "bold"))

        t.configure(state="disabled")

    # ---------- exports ----------

    def export_pdf(self):
        default = f"invoice_{self.sale['id']:06d}.pdf"
        path = filedialog.asksaveasfilename(
            parent=self, defaultextension=".pdf", initialfile=default,
            filetypes=[("PDF", "*.pdf")],
        )
        if not path:
            return
        create_invoice(self.sale, self.items, path)
        messagebox.showinfo("Exported", f"Invoice saved to:\n{os.path.abspath(path)}")

    def export_txt(self):
        default = f"receipt_{self.sale['id']:06d}.txt"
        path = filedialog.asksaveasfilename(
            parent=self, defaultextension=".txt", initialfile=default,
            filetypes=[("Text", "*.txt")],
        )
        if not path:
            return
        with open(path, "w") as f:
            f.write(self.text.get("1.0", tk.END))
        messagebox.showinfo("Exported", f"Receipt saved to:\n{os.path.abspath(path)}")