class Sale:
    """
    Handles sales transactions (shopping cart).
    """

    def __init__(self):
        self.items = []

    def add_item(self, product, quantity):
        """
        Add a product to the cart.

        product may be a dict/row with name/price, or a Product object.
        """
        self.items.append(
            {
                "product": product,
                "quantity": quantity,
            }
        )

    def remove_item(self, index):
        if 0 <= index < len(self.items):
            del self.items[index]

    def clear(self):
        self.items = []

    def calculate_total(self):
        """
        Compute the cart total.
        """
        total = 0
        for item in self.items:
            price = getattr(item["product"], "price", item["product"]["price"])
            total += price * item["quantity"]
        return round(total, 2)

    def item_count(self):
        return len(self.items)