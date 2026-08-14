class Sale:
    """
    Represents a sales transaction.
    """


    def __init__(self):
        """
        Store sales history.
        """

        self.sales = []



    def make_sale(self, product, quantity):
        """
        Sell product and calculate amount.
        """

        if product.reduce_stock(quantity):

            total = product.price * quantity

            self.sales.append(
                {
                    "product": product.name,
                    "quantity": quantity,
                    "total": total
                }
            )

            return total


        return None



    def total_sales(self):
        """
        Calculate all sales.
        """

        total = 0

        for sale in self.sales:
            total += sale["total"]

        return total