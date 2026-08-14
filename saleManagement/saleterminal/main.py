import tkinter as tk
from tkinter import messagebox


from product import Product
from inventory import Inventory
from sale import Sale



# Create application objects

inventory = Inventory()

sales = Sale()



# -----------------------------
# Functions
# -----------------------------


def add_product():

    product = Product(
        id_entry.get(),
        name_entry.get(),
        float(price_entry.get()),
        int(quantity_entry.get())
    )


    inventory.add_product(product)


    messagebox.showinfo(
        "Success",
        "Product Added"
    )


    display_products()



def sell_product():

    product_id = sell_id_entry.get()

    quantity = int(
        sell_quantity_entry.get()
    )


    product = inventory.get_product(
        product_id
    )


    if product:


        result = sales.make_sale(
            product,
            quantity
        )


        if result:

            messagebox.showinfo(
                "Sale",
                f"Sold Successfully\nTotal: ${result}"
            )

        else:

            messagebox.showerror(
                "Error",
                "Not enough stock"
            )


    else:

        messagebox.showerror(
            "Error",
            "Product not found"
        )


    display_products()



def display_products():

    products_box.delete(
        0,
        tk.END
    )


    for product in inventory.show_products():

        products_box.insert(
            tk.END,
            str(product)
        )



def show_sales():

    messagebox.showinfo(
        "Sales",
        f"Total Sales: ${sales.total_sales()}"
    )



# -----------------------------
# GUI Window
# -----------------------------


window = tk.Tk()

window.title(
    "Stock & Sales Management System"
)

window.geometry(
    "700x600"
)



# Product Section

tk.Label(
    window,
    text="Add Product",
    font=("Arial",16)
).pack()



id_entry = tk.Entry(window)

id_entry.pack()

id_entry.insert(
    0,
    "Product ID"
)



name_entry = tk.Entry(window)

name_entry.pack()

name_entry.insert(
    0,
    "Product Name"
)



price_entry = tk.Entry(window)

price_entry.pack()

price_entry.insert(
    0,
    "Price"
)



quantity_entry = tk.Entry(window)

quantity_entry.pack()

quantity_entry.insert(
    0,
    "Quantity"
)



tk.Button(
    window,
    text="Add Product",
    command=add_product
).pack(
    pady=10
)



# Display Products


tk.Label(
    window,
    text="Products",
    font=("Arial",16)
).pack()



products_box = tk.Listbox(
    window,
    width=60
)

products_box.pack(
    pady=10
)



# Sales Section


tk.Label(
    window,
    text="Sell Product",
    font=("Arial",16)
).pack()



sell_id_entry = tk.Entry(window)

sell_id_entry.pack()

sell_id_entry.insert(
    0,
    "Product ID"
)



sell_quantity_entry = tk.Entry(window)

sell_quantity_entry.pack()

sell_quantity_entry.insert(
    0,
    "Quantity"
)



tk.Button(
    window,
    text="Sell",
    command=sell_product
).pack(
    pady=5
)



tk.Button(
    window,
    text="Show Total Sales",
    command=show_sales
).pack()



window.mainloop()