"""
Sales service: customers, cart checkout and transactions.
"""

import datetime


class SalesService:
    """
    Handles customers and sales transactions.
    """

    def __init__(self, db):
        self.db = db

    # ---------- customers ----------

    def add_customer(self, name, phone, email=""):
        name = (name or "").strip()
        if not name:
            raise ValueError("Customer name is required.")
        self.db.execute(
            "INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)",
            (name, phone or "", email or ""),
        )
        return self.db.last_id()

    def update_customer(self, customer_id, name, phone, email=""):
        self.db.execute(
            "UPDATE customers SET name = ?, phone = ?, email = ? WHERE id = ?",
            (name, phone or "", email or "", customer_id),
        )

    def delete_customer(self, customer_id):
        self.db.execute("DELETE FROM customers WHERE id = ?", (customer_id,))

    def all_customers(self):
        return self.db.fetch("SELECT * FROM customers ORDER BY name")

    def get_customer(self, customer_id):
        return self.db.fetchone("SELECT * FROM customers WHERE id = ?", (customer_id,))

    def customer_purchases(self, customer_id):
        return self.db.fetch(
            "SELECT * FROM sales WHERE customer_id = ? ORDER BY date DESC",
            (customer_id,),
        )

    def customer_count(self):
        row = self.db.fetchone("SELECT COUNT(*) AS c FROM customers")
        return row["c"] if row else 0

    # ---------- sales ----------

    def checkout(self, cart_items, customer_id, user_id):
        """
        Persist a sale, reduce stock and return the new sale id.

        cart_items: list of dicts {"product": row, "quantity": int}
        """
        if not cart_items:
            raise ValueError("Cart is empty.")

        # Validate stock first
        for item in cart_items:
            product = item["product"]
            qty = item["quantity"]
            if qty <= 0:
                raise ValueError("Quantity must be positive.")
            if product["quantity"] < qty:
                raise ValueError(f"Not enough stock for {product['name']}.")

        total = round(
            sum(item["product"]["price"] * item["quantity"] for item in cart_items), 2
        )

        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.db.execute(
            "INSERT INTO sales (customer_id, user_id, total, date) VALUES (?, ?, ?, ?)",
            (customer_id, user_id, total, now),
        )
        sale_id = self.db.last_id()

        for item in cart_items:
            product = item["product"]
            qty = item["quantity"]
            self.db.execute(
                "INSERT INTO sale_items (sale_id, product_id, product_name, quantity, price) "
                "VALUES (?, ?, ?, ?, ?)",
                (sale_id, product["id"], product["name"], qty, product["price"]),
            )
            self.db.execute(
                "UPDATE products SET quantity = quantity - ? WHERE id = ?",
                (qty, product["id"]),
            )

        return sale_id

    def get_sale(self, sale_id):
        return self.db.fetchone(
            """
            SELECT s.*, c.name AS customer_name, c.phone AS customer_phone, u.username
            FROM sales s
            LEFT JOIN customers c ON c.id = s.customer_id
            LEFT JOIN users u ON u.id = s.user_id
            WHERE s.id = ?
            """,
            (sale_id,),
        )

    def sale_items(self, sale_id):
        return self.db.fetch(
            "SELECT * FROM sale_items WHERE sale_id = ?", (sale_id,)
        )

    def recent_sales(self, limit=100):
        return self.db.fetch(
            """
            SELECT s.*, c.name AS customer_name, u.username
            FROM sales s
            LEFT JOIN customers c ON c.id = s.customer_id
            LEFT JOIN users u ON u.id = s.user_id
            ORDER BY s.date DESC LIMIT ?
            """,
            (limit,),
        )

    def sales_by_date(self, date):
        return self.db.fetch(
            """
            SELECT s.*, c.name AS customer_name
            FROM sales s LEFT JOIN customers c ON c.id = s.customer_id
            WHERE date(s.date) = ?
            ORDER BY s.date
            """,
            (date,),
        )

    def todays_total(self):
        today = datetime.date.today().isoformat()
        row = self.db.fetchone(
            "SELECT COALESCE(SUM(total), 0) AS t FROM sales WHERE date(date) = ?",
            (today,),
        )
        return row["t"] if row else 0

    def todays_sale_count(self):
        today = datetime.date.today().isoformat()
        row = self.db.fetchone(
            "SELECT COUNT(*) AS c FROM sales WHERE date(date) = ?", (today,)
        )
        return row["c"] if row else 0