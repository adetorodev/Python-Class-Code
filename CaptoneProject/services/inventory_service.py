"""
Inventory service: products, categories and stock tracking.
"""


class InventoryService:
    """
    Handles products and categories.
    """

    def __init__(self, db):
        self.db = db

    # ---------- categories ----------

    def add_category(self, name):
        name = (name or "").strip()
        if not name:
            raise ValueError("Category name is required.")
        existing = self.db.fetchone(
            "SELECT id FROM categories WHERE name = ?", (name,)
        )
        if existing:
            raise ValueError("Category already exists.")
        self.db.execute("INSERT INTO categories (name) VALUES (?)", (name,))

    def all_categories(self):
        return self.db.fetch("SELECT id, name FROM categories ORDER BY name")

    def category_map(self):
        return {row["id"]: row["name"] for row in self.all_categories()}

    # ---------- products ----------

    def add_product(self, name, category_id, price, quantity, threshold=5):
        name = (name or "").strip()
        if not name:
            raise ValueError("Product name is required.")
        if price is None or price < 0:
            raise ValueError("Price must be a positive number.")
        if quantity is None or quantity < 0:
            raise ValueError("Quantity must be a positive number.")

        self.db.execute(
            "INSERT INTO products (name, category_id, price, quantity, low_stock_threshold) "
            "VALUES (?, ?, ?, ?, ?)",
            (name, category_id or None, float(price), int(quantity), int(threshold)),
        )
        return self.db.last_id()

    def update_product(self, product_id, name, category_id, price, quantity, threshold=None):
        if threshold is None:
            threshold = 5
        self.db.execute(
            "UPDATE products SET name = ?, category_id = ?, price = ?, quantity = ?, "
            "low_stock_threshold = ? WHERE id = ?",
            (name, category_id or None, float(price), int(quantity), int(threshold), product_id),
        )

    def adjust_stock(self, product_id, delta):
        """Increase (positive) or decrease (negative) stock."""
        self.db.execute(
            "UPDATE products SET quantity = quantity + ? WHERE id = ?",
            (int(delta), product_id),
        )

    def delete_product(self, product_id):
        self.db.execute("DELETE FROM products WHERE id = ?", (product_id,))

    def get_product(self, product_id):
        return self.db.fetchone(
            """
            SELECT p.*, c.name AS category_name
            FROM products p LEFT JOIN categories c ON c.id = p.category_id
            WHERE p.id = ?
            """,
            (product_id,),
        )

    def search_products(self, term="", category_id=None):
        sql = """
            SELECT p.*, c.name AS category_name
            FROM products p LEFT JOIN categories c ON c.id = p.category_id
            WHERE 1=1
        """
        params = []
        if term:
            sql += " AND (p.name LIKE ? OR c.name LIKE ?)"
            like = f"%{term}%"
            params += [like, like]
        if category_id:
            sql += " AND p.category_id = ?"
            params.append(category_id)
        sql += " ORDER BY p.name"
        return self.db.fetch(sql, tuple(params))

    def all_products(self):
        return self.db.fetch(
            """
            SELECT p.*, c.name AS category_name
            FROM products p LEFT JOIN categories c ON c.id = p.category_id
            ORDER BY p.name
            """
        )

    def low_stock(self, threshold=5):
        return self.db.fetch(
            """
            SELECT p.*, c.name AS category_name
            FROM products p LEFT JOIN categories c ON c.id = p.category_id
            WHERE p.quantity <= p.low_stock_threshold
            ORDER BY p.quantity ASC
            """
        )

    def low_stock_count(self):
        row = self.db.fetchone(
            "SELECT COUNT(*) AS c FROM products WHERE quantity <= low_stock_threshold"
        )
        return row["c"] if row else 0

    def product_count(self):
        row = self.db.fetchone("SELECT COUNT(*) AS c FROM products")
        return row["c"] if row else 0