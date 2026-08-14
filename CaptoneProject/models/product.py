class Product:
    """
    Represents store products.
    """

    def __init__(self, name, price, quantity):
        self.name = name
        self.price = price
        self.quantity = quantity

    def reduce_stock(self, amount):
        """
        Reduce product quantity after sale.
        """
        if amount <= self.quantity:
            self.quantity -= amount
            return True
        return False

    @property
    def is_low(self):
        return self.quantity <= 0