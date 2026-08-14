class Product:
    """
    Represents a product in the inventory.
    """

    def __init__(self, product_id, name, price, quantity):
        """
        Initialize product details.
        """

        self.product_id = product_id
        self.name = name
        self.price = price
        self.quantity = quantity


    def reduce_stock(self, amount):
        """
        Reduce product quantity after a sale.
        """

        if amount <= self.quantity:
            self.quantity -= amount
            return True

        return False


    def __str__(self):
        """
        Return product information.
        """

        return (
            f"{self.product_id} | "
            f"{self.name} | "
            f"${self.price} | "
            f"Stock: {self.quantity}"
        )
