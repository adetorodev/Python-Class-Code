"""ReceiptGen GUI database layer — SQLite mirror of the web app schema."""
import json
import os
import sqlite3
from datetime import datetime
from uuid import uuid4

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "receiptgen_gui.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT NOT NULL,
            session_token TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS businesses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            business_name TEXT NOT NULL,
            address TEXT,
            email TEXT,
            phone TEXT,
            website TEXT,
            tax_number TEXT,
            currency TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            address TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS receipts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_number TEXT NOT NULL,
            user_id TEXT NOT NULL,
            business_id INTEGER NOT NULL,
            customer_id INTEGER NOT NULL,
            issue_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            subtotal REAL NOT NULL,
            discount REAL NOT NULL,
            tax REAL NOT NULL,
            total REAL NOT NULL,
            payment_method TEXT,
            status TEXT NOT NULL,
            notes TEXT,
            currency TEXT,
            items TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE NOT NULL,
            theme TEXT NOT NULL,
            default_currency TEXT NOT NULL,
            display_name TEXT
        )
        """
    )
    conn.commit()
    conn.close()


init_db()


def register_user(name, email, password):
    conn = get_db()
    existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
    if existing:
        conn.close()
        return None, "An account with that email already exists."
    token = f"sess-{uuid4().hex}"
    conn.execute(
        "INSERT INTO users (name, email, password, created_at, session_token) VALUES (?, ?, ?, ?, ?)",
        (name, email, password, datetime.utcnow().isoformat(), token),
    )
    conn.commit()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return dict(user), None


def login_user(email, password):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    if not user or user["password"] != password:
        return None, "Invalid email or password."
    return dict(user), None


def list_businesses(user_email):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM businesses WHERE user_id = ? ORDER BY id DESC", (user_email,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def create_business(user_email, data):
    conn = get_db()
    cursor = conn.execute(
        """INSERT INTO businesses
           (user_id, business_name, address, email, phone, website, tax_number, currency, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_email,
            data.get("business_name", ""),
            data.get("address"),
            data.get("email"),
            data.get("phone"),
            data.get("website"),
            data.get("tax_number"),
            data.get("currency"),
            datetime.utcnow().isoformat(),
        ),
    )
    conn.commit()
    business_id = cursor.lastrowid
    conn.close()
    return business_id


def delete_business(user_email, business_id):
    conn = get_db()
    conn.execute("DELETE FROM businesses WHERE id = ? AND user_id = ?", (business_id, user_email))
    conn.commit()
    conn.close()


def list_customers(user_email):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM customers WHERE user_id = ? ORDER BY id DESC", (user_email,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def create_customer(user_email, data):
    conn = get_db()
    cursor = conn.execute(
        """INSERT INTO customers (user_id, name, email, phone, address, created_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            user_email,
            data.get("name", ""),
            data.get("email"),
            data.get("phone"),
            data.get("address"),
            datetime.utcnow().isoformat(),
        ),
    )
    conn.commit()
    customer_id = cursor.lastrowid
    conn.close()
    return customer_id


def delete_customer(user_email, customer_id):
    conn = get_db()
    conn.execute("DELETE FROM customers WHERE id = ? AND user_id = ?", (customer_id, user_email))
    conn.commit()
    conn.close()


def create_receipt(user_email, business_id, customer_id, payment_method, currency,
                   discount, tax_rate, notes, status, items):
    subtotal = round(sum(item["quantity"] * item["price"] for item in items), 2)
    discount_amount = round(discount or 0.0, 2)
    tax_amount = round((subtotal - discount_amount) * (tax_rate or 0.0) / 100.0, 2)
    total = round(subtotal - discount_amount + tax_amount, 2)

    conn = get_db()
    count_row = conn.execute(
        "SELECT COUNT(*) as count FROM receipts WHERE user_id = ?", (user_email,)
    ).fetchone()
    receipt_number = f"REC-{datetime.utcnow().year}-{count_row['count'] + 1:06d}"
    items_payload = [
        {
            "description": item["description"],
            "quantity": item["quantity"],
            "price": item["price"],
            "total": round(item["quantity"] * item["price"], 2),
        }
        for item in items
    ]
    cursor = conn.execute(
        """INSERT INTO receipts
           (receipt_number, user_id, business_id, customer_id, issue_date, due_date,
            subtotal, discount, tax, total, payment_method, status, notes, currency,
            items, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            receipt_number,
            user_email,
            business_id,
            customer_id,
            datetime.utcnow().date().isoformat(),
            datetime.utcnow().date().isoformat(),
            subtotal,
            discount_amount,
            tax_amount,
            total,
            payment_method,
            status,
            notes,
            currency,
            json.dumps(items_payload),
            datetime.utcnow().isoformat(),
        ),
    )
    conn.commit()
    receipt_id = cursor.lastrowid
    conn.close()
    return get_receipt(user_email, receipt_id)


def list_receipts(user_email, search="", status="", limit=None):
    conn = get_db()
    rows = conn.execute(
        """SELECT r.*, b.business_name, c.name AS customer_name
           FROM receipts r
           LEFT JOIN businesses b ON b.id = r.business_id
           LEFT JOIN customers c ON c.id = r.customer_id
           WHERE r.user_id = ?
           ORDER BY r.id DESC""",
        (user_email,),
    ).fetchall()
    conn.close()
    receipts = [dict(row) for row in rows]
    if search:
        search = search.strip().lower()
        receipts = [
            r for r in receipts
            if search in str(r.get("receipt_number", "")).lower()
            or search in str(r.get("customer_name", "")).lower()
            or search in str(r.get("business_name", "")).lower()
            or search in str(r.get("total", "")).lower()
        ]
    if status:
        receipts = [r for r in receipts if str(r.get("status", "")).lower() == status.lower()]
    if limit:
        receipts = receipts[:limit]
    return receipts


def get_receipt(user_email, receipt_id):
    conn = get_db()
    row = conn.execute(
        """SELECT r.*, b.business_name, c.name AS customer_name
           FROM receipts r
           LEFT JOIN businesses b ON b.id = r.business_id
           LEFT JOIN customers c ON c.id = r.customer_id
           WHERE r.id = ? AND r.user_id = ?""",
        (receipt_id, user_email),
    ).fetchone()
    conn.close()
    if not row:
        return None
    receipt = dict(row)
    receipt["items"] = json.loads(receipt["items"]) if receipt.get("items") else []
    return receipt


def delete_receipt(user_email, receipt_id):
    conn = get_db()
    conn.execute("DELETE FROM receipts WHERE id = ? AND user_id = ?", (receipt_id, user_email))
    conn.commit()
    conn.close()


def get_settings(user_email):
    conn = get_db()
    row = conn.execute("SELECT * FROM settings WHERE user_id = ?", (user_email,)).fetchone()
    conn.close()
    return dict(row) if row else None


def save_settings(user_email, theme, default_currency, display_name):
    conn = get_db()
    existing = conn.execute("SELECT id FROM settings WHERE user_id = ?", (user_email,)).fetchone()
    if existing:
        conn.execute(
            "UPDATE settings SET theme = ?, default_currency = ?, display_name = ? WHERE user_id = ?",
            (theme, default_currency, display_name, user_email),
        )
    else:
        conn.execute(
            "INSERT INTO settings (user_id, theme, default_currency, display_name) VALUES (?, ?, ?, ?)",
            (user_email, theme, default_currency, display_name),
        )
    conn.commit()
    conn.close()


def dashboard_stats(user_email):
    conn = get_db()
    business_count = conn.execute(
        "SELECT COUNT(*) as c FROM businesses WHERE user_id = ?", (user_email,)
    ).fetchone()["c"]
    customer_count = conn.execute(
        "SELECT COUNT(*) as c FROM customers WHERE user_id = ?", (user_email,)
    ).fetchone()["c"]
    receipt_count = conn.execute(
        "SELECT COUNT(*) as c FROM receipts WHERE user_id = ?", (user_email,)
    ).fetchone()["c"]
    total_revenue = conn.execute(
        "SELECT COALESCE(SUM(total), 0) as t FROM receipts WHERE user_id = ?", (user_email,)
    ).fetchone()["t"]
    conn.close()
    return {
        "business_count": business_count,
        "customer_count": customer_count,
        "receipt_count": receipt_count,
        "total_revenue": round(total_revenue or 0.0, 2),
    }


def analytics(user_email):
    receipts = list_receipts(user_email)
    count = len(receipts)
    revenue = round(sum(r.get("total", 0.0) for r in receipts), 2)
    average = round(revenue / count, 2) if count else 0.0
    return {
        "receipt_count": count,
        "total_revenue": revenue,
        "average_receipt": average,
    }