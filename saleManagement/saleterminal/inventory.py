class Inventory:
    """
    Manages all products in the system.
    """


    def __init__(self):
        """
        Create empty inventory.
        """

        self.products = []


    def add_product(self, product):
        """
        Add product into inventory.
        """

        self.products.append(product)



    def get_product(self, product_id):
        """
        Search product using ID.
        """

        for product in self.products:

            if product.product_id == product_id:
                return product

        return None



    def show_products(self):
        """
        Return all products.
        """

        return self.products
