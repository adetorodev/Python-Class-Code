"""
Reports & analytics page for BizManager Pro.
"""

import datetime
import tkinter as tk
from tkinter import ttk, messagebox

import matplotlib

matplotlib.use("TkAgg")

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from gui import theme
from services.report_service import ReportService


class ReportsPage(tk.Frame):
    """Daily / monthly sales and best-seller analytics with charts."""

    def __init__(self, parent, db, role):
        super().__init__(parent, bg=theme.BG)
        self.db = db
        self.service = ReportService(db)
        self._build()
        self.load_defaults()

    # ---------- UI ----------

    def _build(self):
        header = tk.Frame(self, bg=theme.BG)
        header.pack(fill="x", padx=16, pady=(14, 6))
        theme.label(header, "📊 Reports & Analytics", font=theme.FONT_TITLE,
                    fg=theme.TEXT, bg=theme.BG).pack(side="left")

        controls = tk.Frame(self, bg=theme.BG)
        controls.pack(fill="x", padx=16, pady=(0, 8))

        theme.ghost_button(controls, "Daily Sales", lambda: self.show_daily(), color=theme.BLUE).pack(side="left", padx=(0, 6))
        theme.ghost_button(controls, "Monthly Revenue", lambda: self.show_monthly(), color=theme.AMBER).pack(side="left", padx=(0, 6))
        theme.ghost_button(controls, "Best Sellers", lambda: self.show_best(), color=theme.GREEN).pack(side="left", padx=(0, 6))
        theme.ghost_button(controls, "Categories", lambda: self.show_categories(), color=theme.PINK).pack(side="left", padx=(0, 6))

        self.date_entry = theme.entry(controls, datetime.date.today().isoformat(), width=12)
        self.date_entry.pack(side="right")
        theme.label(controls, "Date:", font=theme.FONT_SMALL, fg=theme.MUTED, bg=theme.BG).pack(side="right", padx=(0, 6))

        # Summary card
        self.summary = theme.card(self)
        self.summary.pack(fill="x", padx=16, pady=(0, 8))
        self.summary_label = theme.label(self.summary, "", font=theme.FONT_HEAD,
                                         fg=theme.TEXT, bg=theme.CARD)
        self.summary_label.pack(padx=16, pady=12)

        # Split: table + chart
        body = tk.Frame(self, bg=theme.BG)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        table_card = theme.card(body)
        table_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.tree = ttk.Treeview(table_card, columns=("c1", "c2", "c3"), show="headings")
        for col, text in {"c1": ("Column 1", 120), "c2": ("Column 2", 120), "c3": ("Column 3", 120)}.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=8, pady=8)

        chart_card = theme.card(body)
        chart_card.pack(side="right", fill="both", expand=True, padx=(8, 0))
        self.figure = Figure(figsize=(4.5, 4), dpi=90, facecolor=theme.ENTRY_BG)
        self.canvas = FigureCanvasTkAgg(self.figure, master=chart_card)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)

    # ---------- views ----------

    def load_defaults(self):
        self.show_daily()

    def _set_columns(self, headers):
        self.tree.delete(*self.tree.get_children())
        for col, text in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=140, anchor="center")

    def _fill(self, rows):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in rows:
            self.tree.insert("", "end", values=r)

    def _plot(self, title, labels, values, kind="bar", color=theme.BLUE):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_facecolor(theme.ENTRY_BG)
        self.figure.patch.set_facecolor(theme.ENTRY_BG)
        if kind == "bar":
            ax.bar(labels, values, color=color)
        elif kind == "pie":
            if not values or sum(values) <= 0:
                ax.text(0.5, 0.5, "No sales data yet",
                        ha="center", va="center", color=theme.MUTED, fontsize=12)
                ax.set_axis_off()
            else:
                ax.pie(values, labels=labels, autopct="%1.0f%%", colors=[
                    theme.BLUE, theme.GREEN, theme.AMBER, theme.PINK, theme.CYAN, theme.PRIMARY])
        ax.set_title(title, color=theme.TEXT, fontsize=11)
        ax.tick_params(colors=theme.TEXT)
        for spine in ax.spines.values():
            spine.set_color(theme.BORDER)
        self.canvas.draw()

    # ---------- daily ----------

    def show_daily(self):
        date = self.date_entry.get().strip()
        try:
            datetime.date.fromisoformat(date)
        except ValueError:
            messagebox.showerror("Error", "Invalid date. Use YYYY-MM-DD.")
            return

        sales = self.service.daily_sales(date)
        total = self.service.daily_total(date)

        self._set_columns({"c1": "Invoice", "c2": "Customer", "c3": "Total ($)"})
        rows = [(f"#{s['id']:06d}", s["customer_name"] or "Walk-in", f"{s['total']:.2f}") for s in sales]
        self._fill(rows)

        self.summary_label.config(
            text=f"📅 Daily Sales for {date}  |  Orders: {len(sales)}  |  Revenue: ${total:.2f}",
            fg=theme.GREEN,
        )

        series = self.service.sales_by_day(7)
        self._plot("Last 7 days revenue", [d["day"][5:] for d in series], [d["total"] for d in series])

    # ---------- monthly ----------

    def show_monthly(self):
        today = datetime.date.today()
        revenue = self.service.monthly_revenue()

        self._set_columns({"c1": "Month", "c2": "Orders", "c3": "Revenue ($)"})
        series = self.service.monthly_series(6)
        rows = [(f"{today.year}-{today.month:02d}", revenue["orders"], f"{revenue['total']:.2f}")]
        self._fill(rows)

        self.summary_label.config(
            text=f"📆 Revenue for {today.year}-{today.month:02d}: ${revenue['total']:.2f}",
            fg=theme.AMBER,
        )
        self._plot("Monthly revenue (last 6 months)", [s["label"][2:] for s in series],
                   [s["total"] for s in series], color=theme.AMBER)

    # ---------- best sellers ----------

    def show_best(self):
        best = self.service.best_selling()

        self._set_columns({"c1": "Product", "c2": "Units Sold", "c3": "Revenue ($)"})
        rows = [(b["name"], b["quantity"], f"{b['revenue']:.2f}") for b in best]
        self._fill(rows)

        self.summary_label.config(text="🏆 Best Selling Products", fg=theme.GREEN)
        self._plot("Best sellers (units)", [b["name"][:14] for b in best],
                   [b["quantity"] for b in best], color=theme.GREEN)

    # ---------- categories ----------

    def show_categories(self):
        data = self.service.sales_by_category()

        self._set_columns({"c1": "Category", "c2": "Revenue ($)", "c3": "Share"})
        total = sum(d["revenue"] for d in data) or 1
        rows = [(d["category"], f"{d['revenue']:.2f}", f"{d['revenue'] / total * 100:.1f}%") for d in data]
        self._fill(rows)

        self.summary_label.config(text="🗂 Sales by Category", fg=theme.PINK)
        self._plot("Revenue by category", [d["category"] for d in data],
                   [d["revenue"] for d in data], kind="pie")