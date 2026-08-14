class Customer:
    """
    Stores customer information.
    """

    def __init__(self, name, phone, email=""):
        self.name = name
        self.phone = phone
        self.email = email