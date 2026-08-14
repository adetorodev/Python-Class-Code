"""
Database schema and seed data for BizManager Pro.
"""

import hashlib


SCHEMA = """
CREATE TABLE IF NOT EXISTS users
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'Staff'
);

CREATE TABLE IF NOT EXISTS categories
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS products
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER,
    price REAL NOT NULL DEFAULT 0,
    quantity INTEGER NOT NULL DEFAULT 0,
    low_stock_threshold INTEGER NOT NULL DEFAULT 5,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE TABLE IF NOT EXISTS customers
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT
);

CREATE TABLE IF NOT EXISTS sales
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    user_id INTEGER,
    total REAL NOT NULL DEFAULT 0,
    date TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS sale_items
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_id INTEGER NOT NULL,
    product_id INTEGER,
    product_name TEXT,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    FOREIGN KEY (sale_id) REFERENCES sales(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);
"""


def hash_password(password):
    """Hash a password with SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def create_tables(db):
    """Create all application tables."""
    db.script(SCHEMA)


def seed_data(db):
    """Insert default users, categories and sample products if empty."""

    if not db.fetchone("SELECT id FROM users LIMIT 1"):
        users = [
            ("admin", hash_password("admin123"), "Admin"),
            ("cashier", hash_password("cashier123"), "Staff"),
        ]
        db.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)", users[0]
        )
        db.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)", users[1]
        )

    if not db.fetchone("SELECT id FROM categories LIMIT 1"):
        categories = [
            ("Electronics",),
            ("Clothing",),
            ("Food & Beverages",),
            ("Books",),
            ("Pharmacy",),
        ]
        for cat in categories:
            db.execute("INSERT INTO categories (name) VALUES (?)", cat)

    if not db.fetchone("SELECT id FROM products LIMIT 1"):
        cat_ids = {
            row["name"]: row["id"]
            for row in db.fetch("SELECT id, name FROM categories")
        }
        products = [
            ("Laptop", cat_ids.get("Electronics"), 800.00, 10),
            ("Wireless Mouse", cat_ids.get("Electronics"), 20.00, 40),
            ("USB-C Cable", cat_ids.get("Electronics"), 8.50, 60),
            ("T-Shirt", cat_ids.get("Clothing"), 15.00, 30),
            ("Jeans", cat_ids.get("Clothing"), 45.00, 15),
            ("Coffee (Large)", cat_ids.get("Food & Beverages"), 3.50, 4),
            ("Water Bottle", cat_ids.get("Food & Beverages"), 1.20, 50),
            ("Python Crash Course", cat_ids.get("Books"), 29.99, 12),
            ("Paracetamol 500mg", cat_ids.get("Pharmacy"), 2.50, 8),
            ("Bandages", cat_ids.get("Pharmacy"), 4.00, 20),
        ]
        for name, cat_id, price, qty in products:
            db.execute(
                "INSERT INTO products (name, category_id, price, quantity) VALUES (?, ?, ?, ?)",
                (name, cat_id, price, qty),
            )

    if not db.fetchone("SELECT id FROM customers LIMIT 1"):
        customers = [
            ("Walk-in Customer", "", ""),
            ("John Doe", "0712-345-678", "john@example.com"),
            ("Jane Smith", "0798-765-432", "jane@example.com"),
        ]
        for cust in customers:
            db.execute(
                "INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)", cust
            )