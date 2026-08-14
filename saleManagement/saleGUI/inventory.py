from product import Product


class Inventory:
    """
    Manages all products in the system (persisted to SQLite).
    """


    def __init__(self, db):
        """
        Store a reference to the shared database.
        """

        self.db = db


    def add_product(self, product):
        """
        Add (or replace) a product in the database.
        """

        self.db.conn.execute(
            "INSERT OR REPLACE INTO products "
            "(product_id, name, price, quantity) VALUES (?, ?, ?, ?)",
            (product.product_id, product.name, product.price, product.quantity),
        )
        self.db.conn.commit()


    def get_product(self, product_id):
        """
        Search product using ID.
        """

        row = self.db.conn.execute(
            "SELECT product_id, name, price, quantity "
            "FROM products WHERE product_id = ?",
            (product_id,),
        ).fetchone()

        if row:
            return Product(*row)

        return None


    def update_quantity(self, product_id, quantity):
        """
        Persist a new stock level for a product.
        """

        self.db.conn.execute(
            "UPDATE products SET quantity = ? WHERE product_id = ?",
            (quantity, product_id),
        )
        self.db.conn.commit()


    def show_products(self):
        """
        Return all products from the database.
        """

        rows = self.db.conn.execute(
            "SELECT product_id, name, price, quantity "
            "FROM products ORDER BY product_id"
        ).fetchall()

        return [Product(*row) for row in rows]
