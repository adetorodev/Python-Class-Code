class Sale:
    """
    Represents a sales transaction (persisted to SQLite).
    """


    def __init__(self, db):
        """
        Store a reference to the shared database.
        """

        self.db = db


    def make_sale(self, product, quantity):
        """
        Sell product, calculate amount and record it.
        """

        if product.reduce_stock(quantity):

            total = product.price * quantity

            self.db.conn.execute(
                "INSERT INTO sales (product, quantity, total) "
                "VALUES (?, ?, ?)",
                (product.name, quantity, total),
            )
            self.db.conn.commit()

            return total


        return None


    def total_sales(self):
        """
        Calculate all sales.
        """

        row = self.db.conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM sales"
        ).fetchone()

        return row[0]


    def show_sales(self):
        """
        Return all sales history.
        """

        rows = self.db.conn.execute(
            "SELECT product, quantity, total, timestamp "
            "FROM sales ORDER BY id"
        ).fetchall()

        return rows