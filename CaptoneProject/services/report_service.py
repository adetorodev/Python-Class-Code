"""
Reporting service: sales analytics and dashboard stats.
"""

import datetime


class ReportService:
    """
    Generates business reports.
    """

    def __init__(self, db):
        self.db = db

    # ---------- dashboard stats ----------

    def stats(self, inventory, sales):
        return {
            "products": inventory.product_count(),
            "customers": sales.customer_count(),
            "today_sales": sales.todays_total(),
            "today_orders": sales.todays_sale_count(),
            "low_stock": inventory.low_stock_count(),
        }

    # ---------- daily / monthly ----------

    def daily_sales(self, date):
        """Return rows of sales for a specific date (YYYY-MM-DD)."""
        return self.db.fetch(
            """
            SELECT s.*, c.name AS customer_name
            FROM sales s LEFT JOIN customers c ON c.id = s.customer_id
            WHERE date(s.date) = ?
            ORDER BY s.date
            """,
            (date,),
        )

    def daily_total(self, date):
        row = self.db.fetchone(
            "SELECT COALESCE(SUM(total), 0) AS t FROM sales WHERE date(date) = ?",
            (date,),
        )
        return row["t"] if row else 0

    def sales_by_day(self, days=7):
        """Total revenue per day for the last N days."""
        rows = self.db.fetch(
            """
            SELECT date(date) AS day, SUM(total) AS total, COUNT(*) AS orders
            FROM sales
            WHERE date(date) >= date('now', ?)
            GROUP BY date(date)
            ORDER BY day
            """,
            (f"-{days - 1} days",),
        )
        data = {row["day"]: {"total": row["total"], "orders": row["orders"]} for row in rows}
        result = []
        for i in range(days - 1, -1, -1):
            day = (datetime.date.today() - datetime.timedelta(days=i)).isoformat()
            entry = data.get(day, {"total": 0, "orders": 0})
            result.append({"day": day, "total": entry["total"], "orders": entry["orders"]})
        return result

    def monthly_revenue(self, year=None, month=None):
        """Total revenue for a specific month (defaults to current)."""
        today = datetime.date.today()
        year = year or today.year
        month = month or today.month
        row = self.db.fetchone(
            """
            SELECT COALESCE(SUM(total), 0) AS t, COUNT(*) AS c
            FROM sales
            WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?
            """,
            (str(year), f"{month:02d}"),
        )
        return {"total": row["t"], "orders": row["c"]} if row else {"total": 0, "orders": 0}

    def monthly_series(self, months=6):
        """Revenue for the last N months."""
        today = datetime.date.today()
        result = []
        for i in range(months - 1, -1, -1):
            y = today.year
            m = today.month - i
            while m <= 0:
                m += 12
                y -= 1
            row = self.db.fetchone(
                """
                SELECT COALESCE(SUM(total), 0) AS t
                FROM sales WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?
                """,
                (str(y), f"{m:02d}"),
            )
            label = f"{y}-{m:02d}"
            result.append({"label": label, "total": row["t"] if row else 0})
        return result

    # ---------- best sellers ----------

    def best_selling(self, limit=5):
        return self.db.fetch(
            """
            SELECT si.product_name AS name,
                   SUM(si.quantity) AS quantity,
                   SUM(si.quantity * si.price) AS revenue
            FROM sale_items si
            GROUP BY si.product_name
            ORDER BY quantity DESC
            LIMIT ?
            """,
            (limit,),
        )

    def sales_by_category(self):
        return self.db.fetch(
            """
            SELECT COALESCE(c.name, 'Uncategorized') AS category,
                   SUM(si.quantity * si.price) AS revenue
            FROM sale_items si
            LEFT JOIN products p ON p.id = si.product_id
            LEFT JOIN categories c ON c.id = p.category_id
            GROUP BY category
            ORDER BY revenue DESC
            """
        )