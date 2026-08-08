import json
import sqlite3
from uuid import uuid4
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
from fpdf import FPDF


class CustomerCreate(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None


class ReceiptItemInput(BaseModel):
    description: str
    quantity: int
    price: float


class ReceiptCreate(BaseModel):
    business_id: int
    customer_id: int
    payment_method: Optional[str] = None
    currency: Optional[str] = None
    items: List[ReceiptItemInput]

app = FastAPI(title="ReceiptGen")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

DB_PATH = "receiptgen.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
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
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            role TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


init_db()


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    table = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'").fetchone()
    if not table:
        conn.close()
        init_db()
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
    return conn


class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class BusinessCreate(BaseModel):
    business_name: str
    address: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    tax_number: Optional[str] = None
    currency: Optional[str] = None


def get_current_user(request: Request):
    token = request.cookies.get("session_token")
    if not token:
        return None
    conn = get_db()
    user_row = conn.execute("SELECT * FROM users WHERE session_token = ?", (token,)).fetchone()
    conn.close()
    if not user_row:
        return None
    return dict(user_row)


def get_user_role(user_email: str):
    conn = get_db()
    role_row = conn.execute("SELECT role FROM roles WHERE email = ?", (user_email,)).fetchone()
    conn.close()
    return dict(role_row).get("role") if role_row else "owner"


def _pdf_text(value) -> str:
    if value is None:
        return ""
    text = str(value).replace("\n", " ").replace("\r", " ").strip()
    out = []
    for ch in text:
        try:
            ch.encode("latin-1")
            out.append(ch)
        except UnicodeEncodeError:
            out.append("?")
    return "".join(out)


def _fmt_currency(amount, currency="") -> str:
    number = f"{amount:,.2f}"
    return f"{number} {currency}".strip()


def build_receipt_pdf(receipt: dict, business=None, customer=None) -> bytes:
    business = dict(business) if business else {}
    customer = dict(customer) if customer else {}
    items = receipt.get("items") or []
    currency = receipt.get("currency") or business.get("currency") or ""

    NAVY = (15, 23, 42)
    BLUE = (29, 78, 216)
    BLUE_LIGHT = (219, 234, 254)
    EMERALD = (16, 185, 129)
    AMBER = (245, 158, 11)
    DARK = (30, 41, 59)
    MUTED = (100, 116, 139)
    LIGHT_BG = (248, 250, 252)
    BORDER = (226, 232, 240)
    WHITE = (255, 255, 255)

    pdf = FPDF(format="A4")
    pdf.set_margins(10, 10, 10)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 34, style="F")
    pdf.set_fill_color(*BLUE)
    pdf.rect(0, 34, 210, 2.5, style="F")
    pdf.set_y(8)
    pdf.set_text_color(*WHITE)
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 9, _pdf_text(business.get("business_name") or "Receipt"), ln=1)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(203, 213, 225)
    if business.get("address"):
        pdf.cell(0, 5, _pdf_text(business["address"]), ln=1)
    contact_parts = [p for p in (business.get("phone"), business.get("email"), business.get("website")) if p]
    if contact_parts:
        pdf.cell(0, 5, _pdf_text(" | ".join(contact_parts)), ln=1)
    if business.get("tax_number"):
        pdf.cell(0, 5, f"Tax ID: {_pdf_text(business['tax_number'])}", ln=1)

    pdf.set_y(44)
    pdf.set_text_color(*DARK)
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 9, f"RECEIPT {_pdf_text(receipt.get('receipt_number'))}", ln=1)
    pdf.ln(2)

    pdf.set_fill_color(*LIGHT_BG)
    pdf.rect(10, pdf.get_y(), 190, 13, style="F")
    pdf.set_y(pdf.get_y() + 2)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*MUTED)
    pdf.cell(63, 9, f"DATE   {_pdf_text(receipt.get('issue_date'))}")
    pdf.cell(63, 9, f"PAYMENT   {_pdf_text(receipt.get('payment_method') or '-')}")
    pdf.cell(63, 9, f"STATUS   {_pdf_text((receipt.get('status') or '').upper())}")
    pdf.ln(15)

    pdf.set_text_color(*BLUE)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "BILLED TO", ln=1)
    pdf.set_draw_color(*BLUE)
    pdf.line(10, pdf.get_y(), 35, pdf.get_y())
    pdf.ln(2)
    pdf.set_text_color(*DARK)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, _pdf_text(customer.get("name") or "-"), ln=1)
    pdf.set_text_color(*MUTED)
    if customer.get("email"):
        pdf.cell(0, 6, _pdf_text(customer["email"]), ln=1)
    if customer.get("phone"):
        pdf.cell(0, 6, _pdf_text(customer["phone"]), ln=1)
    if customer.get("address"):
        pdf.cell(0, 6, _pdf_text(customer["address"]), ln=1)
    pdf.ln(6)

    col_w = {"description": 90, "qty": 22, "price": 38, "total": 38}
    pdf.set_draw_color(*BORDER)
    pdf.set_fill_color(*BLUE)
    pdf.set_text_color(*WHITE)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(col_w["description"], 9, "DESCRIPTION", border="LTR", fill=True)
    pdf.cell(col_w["qty"], 9, "QTY", border="LTR", fill=True, align="R")
    pdf.cell(col_w["price"], 9, "UNIT PRICE", border="LTR", fill=True, align="R")
    pdf.cell(col_w["total"], 9, "TOTAL", border="LTR", fill=True, align="R")
    pdf.ln()

    pdf.set_font("Helvetica", "", 10)
    for index, item in enumerate(items):
        if pdf.get_y() > 245:
            pdf.add_page()
        if index % 2 == 1:
            pdf.set_fill_color(*LIGHT_BG)
            fill = True
        else:
            fill = False
        pdf.set_text_color(*DARK)
        pdf.cell(col_w["description"], 8, _pdf_text(item.get("description"))[:70], border="LR", fill=fill)
        pdf.cell(col_w["qty"], 8, str(item.get("quantity")), border=0, fill=fill, align="R")
        pdf.cell(col_w["price"], 8, f"{item.get('price', 0):,.2f}", border=0, fill=fill, align="R")
        pdf.cell(col_w["total"], 8, f"{item.get('total', 0):,.2f}", border="LR", fill=fill, align="R")
        pdf.ln()
    pdf.set_draw_color(*BORDER)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())

    pdf.ln(6)
    label_w = 100
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*MUTED)
    pdf.cell(label_w, 7, "Subtotal", align="R")
    pdf.set_text_color(*DARK)
    pdf.cell(col_w["total"], 7, f"{receipt.get('subtotal', 0):,.2f}", align="R")
    pdf.ln()
    if receipt.get("discount"):
        pdf.set_text_color(*MUTED)
        pdf.cell(label_w, 7, "Discount", align="R")
        pdf.set_text_color(*AMBER)
        pdf.cell(col_w["total"], 7, f"-{receipt.get('discount', 0):,.2f}", align="R")
        pdf.ln()
    if receipt.get("tax"):
        pdf.set_text_color(*MUTED)
        pdf.cell(label_w, 7, "Tax", align="R")
        pdf.set_text_color(*DARK)
        pdf.cell(col_w["total"], 7, f"{receipt.get('tax', 0):,.2f}", align="R")
        pdf.ln()
    pdf.ln(2)

    pdf.set_fill_color(*NAVY)
    pdf.set_text_color(*WHITE)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(label_w, 11, f"GRAND TOTAL ({currency})", align="R", border="LTRB", fill=True)
    pdf.set_fill_color(*EMERALD)
    pdf.cell(col_w["total"], 11, f"{receipt.get('total', 0):,.2f}", align="R", border="LTRB", fill=True)
    pdf.ln()

    if receipt.get("notes"):
        pdf.ln(5)
        pdf.set_fill_color(254, 249, 231)
        pdf.set_text_color(146, 64, 14)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 7, "NOTES", ln=1)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 6, _pdf_text(receipt["notes"]), fill=True)

    pdf.set_y(262)
    pdf.set_draw_color(*BLUE)
    pdf.set_line_width(1.2)
    pdf.line(10, pdf.get_y() - 2, 200, pdf.get_y() - 2)
    pdf.set_line_width(0.2)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(*MUTED)
    pdf.cell(0, 6, f"Thank you for your business - {_pdf_text(business.get('business_name') or '')}", align="C", ln=1)
    pdf.cell(0, 6, _pdf_text(receipt.get("receipt_number")), align="C")
    return bytes(pdf.output())


def _insert_receipt(conn, user, business_id, customer_id, payment_method, currency, discount, tax_rate, notes, status, items):
    subtotal = round(sum(item["quantity"] * item["price"] for item in items), 2)
    discount_amount = round(discount or 0.0, 2)
    tax_amount = round((subtotal - discount_amount) * (tax_rate or 0.0) / 100.0, 2)
    total = round(subtotal - discount_amount + tax_amount, 2)
    receipt_count_row = conn.execute("SELECT COUNT(*) as count FROM receipts WHERE user_id = ?", (user["email"],)).fetchone()
    receipt_number = f"REC-{datetime.utcnow().year}-{(receipt_count_row['count'] + 1):06d}"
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
        "INSERT INTO receipts (receipt_number, user_id, business_id, customer_id, issue_date, due_date, subtotal, discount, tax, total, payment_method, status, notes, currency, items, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            receipt_number,
            user["email"],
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
    receipt = {
        "id": cursor.lastrowid,
        "receipt_number": receipt_number,
        "business_id": business_id,
        "customer_id": customer_id,
        "issue_date": datetime.utcnow().date().isoformat(),
        "due_date": datetime.utcnow().date().isoformat(),
        "subtotal": subtotal,
        "discount": discount_amount,
        "tax": tax_amount,
        "total": total,
        "payment_method": payment_method,
        "status": status,
        "notes": notes,
        "currency": currency,
        "items": items_payload,
    }
    return receipt


@app.get("/", response_class=HTMLResponse)
async def landing(request: Request):
    return templates.TemplateResponse(request, "landing.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/", status_code=303)
    conn = get_db()
    try:
        settings_row = conn.execute("SELECT * FROM settings WHERE user_id = ?", (user["email"],)).fetchone()
        business_count = conn.execute("SELECT COUNT(*) as count FROM businesses WHERE user_id = ?", (user["email"],)).fetchone()["count"]
        customer_count = conn.execute("SELECT COUNT(*) as count FROM customers WHERE user_id = ?", (user["email"],)).fetchone()["count"]
        receipt_count = conn.execute("SELECT COUNT(*) as count FROM receipts WHERE user_id = ?", (user["email"],)).fetchone()["count"]
        total_revenue = conn.execute("SELECT COALESCE(SUM(total), 0) as total FROM receipts WHERE user_id = ?", (user["email"],)).fetchone()["total"]
        recent_rows = conn.execute(
            "SELECT * FROM receipts WHERE user_id = ? ORDER BY id DESC LIMIT 5",
            (user["email"],),
        ).fetchall()
    finally:
        conn.close()

    settings = dict(settings_row) if settings_row else None
    analytics = {
        "business_count": business_count,
        "customer_count": customer_count,
        "receipt_count": receipt_count,
        "total_revenue": round(total_revenue or 0.0, 2),
    }
    recent_receipts = [dict(row) for row in recent_rows]
    created = request.query_params.get("created")
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "request": request,
            "user": user,
            "business_count": analytics["business_count"],
            "customer_count": analytics["customer_count"],
            "receipt_count": analytics["receipt_count"],
            "total_revenue": analytics["total_revenue"],
            "recent_receipts": recent_receipts,
            "theme": settings.get("theme") if settings else "classic",
            "created": created,
        },
    )


@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html", {"request": request})


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"request": request})


@app.post("/register", status_code=201, response_model=None)
async def register(request: Request):
    content_type = request.headers.get("content-type", "")
    is_json = content_type.startswith("application/json")
    if is_json:
        payload = await request.json()
        name = payload.get("name", "")
        email = payload.get("email", "")
        password = payload.get("password", "")
    else:
        form = await request.form()
        name = form.get("name", "")
        email = form.get("email", "")
        password = form.get("password", "")

    conn = get_db()
    existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
    if existing:
        conn.close()
        if is_json:
            return JSONResponse({"detail": "User already exists"}, status_code=409)
        return RedirectResponse(url="/register?error=exists", status_code=303)
    session_token = f"sess-{uuid4().hex}"
    conn.execute(
        "INSERT INTO users (name, email, password, created_at, session_token) VALUES (?, ?, ?, ?, ?)",
        (name, email, password, datetime.utcnow().isoformat(), session_token),
    )
    conn.commit()
    conn.close()

    if is_json:
        response = JSONResponse({"name": name, "email": email}, status_code=201)
    else:
        response = RedirectResponse(url="/dashboard", status_code=303)
    response.set_cookie("session_token", session_token, httponly=True, samesite="lax")
    return response


@app.post("/login", response_model=None)
async def login(request: Request):
    content_type = request.headers.get("content-type", "")
    is_json = content_type.startswith("application/json")
    if is_json:
        payload = await request.json()
        email = payload.get("email", "")
        password = payload.get("password", "")
    else:
        form = await request.form()
        email = form.get("email", "")
        password = form.get("password", "")

    conn = get_db()
    user_row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    if not user_row or user_row["password"] != password:
        if is_json:
            return JSONResponse({"detail": "Invalid credentials"}, status_code=401)
        return RedirectResponse(url="/login?error=invalid", status_code=303)
    if is_json:
        response = JSONResponse({"name": user_row["name"], "email": user_row["email"]}, status_code=200)
    else:
        response = RedirectResponse(url="/dashboard", status_code=303)
    response.set_cookie("session_token", user_row["session_token"], httponly=True, samesite="lax")
    return response


@app.post("/businesses", status_code=201, response_model=None)
async def create_business(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    content_type = request.headers.get("content-type", "")
    is_json = content_type.startswith("application/json")
    if is_json:
        payload = await request.json()
        business_name = payload.get("business_name", "")
        address = payload.get("address")
        email = payload.get("email")
        phone = payload.get("phone")
        website = payload.get("website")
        tax_number = payload.get("tax_number")
        currency = payload.get("currency")
    else:
        form = await request.form()
        business_name = form.get("business_name", "")
        address = form.get("address")
        email = form.get("email")
        phone = form.get("phone")
        website = form.get("website")
        tax_number = form.get("tax_number")
        currency = form.get("currency")

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO businesses (user_id, business_name, address, email, phone, website, tax_number, currency, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (user["email"], business_name, address, email, phone, website, tax_number, currency, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()
    if is_json:
        return JSONResponse(
            {
                "id": cursor.lastrowid,
                "business_name": business_name,
                "address": address,
                "email": email,
                "phone": phone,
                "website": website,
                "tax_number": tax_number,
                "currency": currency,
            },
            status_code=201,
        )
    return RedirectResponse(url="/businesses", status_code=303)


@app.get("/businesses", response_class=HTMLResponse)
async def list_businesses(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_db()
    rows = conn.execute("SELECT * FROM businesses WHERE user_id = ? ORDER BY id DESC", (user["email"],)).fetchall()
    conn.close()
    user_businesses = [dict(row) for row in rows]
    return templates.TemplateResponse(
        request,
        "businesses.html",
        {"request": request, "businesses": user_businesses, "user": user},
    )


@app.post("/customers", status_code=201, response_model=None)
async def create_customer(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    content_type = request.headers.get("content-type", "")
    is_json = content_type.startswith("application/json")
    if is_json:
        payload = await request.json()
        name = payload.get("name", "")
        email = payload.get("email")
        phone = payload.get("phone")
        address = payload.get("address")
    else:
        form = await request.form()
        name = form.get("name", "")
        email = form.get("email")
        phone = form.get("phone")
        address = form.get("address")

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO customers (user_id, name, email, phone, address, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (user["email"], name, email, phone, address, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()
    if is_json:
        return JSONResponse(
            {"id": cursor.lastrowid, "name": name, "email": email, "phone": phone, "address": address},
            status_code=201,
        )
    return RedirectResponse(url="/customers", status_code=303)


@app.get("/customers", response_class=HTMLResponse)
async def list_customers(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_db()
    rows = conn.execute("SELECT * FROM customers WHERE user_id = ? ORDER BY id DESC", (user["email"],)).fetchall()
    conn.close()
    user_customers = [dict(row) for row in rows]
    return templates.TemplateResponse(
        request,
        "customers.html",
        {"request": request, "customers": user_customers, "user": user},
    )


@app.post("/receipts", status_code=201, response_model=None)
async def create_receipt(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    content_type = request.headers.get("content-type", "")
    is_json = content_type.startswith("application/json")
    if is_json:
        payload = await request.json()
        business_id = int(payload.get("business_id", 0))
        customer_id = int(payload.get("customer_id", 0))
        payment_method = payload.get("payment_method")
        currency = payload.get("currency")
        discount = float(payload.get("discount") or 0)
        tax_rate = float(payload.get("tax") or 0)
        notes = payload.get("notes") or ""
        status = payload.get("status") or "draft"
        items = [
            {
                "description": item.get("description", ""),
                "quantity": int(item.get("quantity") or 0),
                "price": float(item.get("price") or 0),
            }
            for item in payload.get("items") or []
        ]
    else:
        form = await request.form()
        business_id = int(form.get("business_id", 0))
        customer_id = int(form.get("customer_id", 0))
        payment_method = form.get("payment_method")
        currency = form.get("currency")
        discount = float(form.get("discount", 0) or 0)
        tax_rate = float(form.get("tax", 0) or 0)
        notes = form.get("notes") or ""
        status = form.get("status") or "draft"
        items = []
        index = 0
        while True:
            description = form.get(f"items[{index}][description]")
            if description is None:
                break
            quantity = int(form.get(f"items[{index}][quantity]", 0) or 0)
            price = float(form.get(f"items[{index}][price]", 0) or 0)
            items.append({"description": description, "quantity": quantity, "price": price})
            index += 1

    conn = get_db()
    business = conn.execute("SELECT * FROM businesses WHERE id = ? AND user_id = ?", (business_id, user["email"])).fetchone()
    customer = conn.execute("SELECT * FROM customers WHERE id = ? AND user_id = ?", (customer_id, user["email"])).fetchone()
    if not business or not customer:
        conn.close()
        if is_json:
            return JSONResponse({"detail": "Business or customer not found"}, status_code=404)
        return RedirectResponse(url="/receipts/new?error=invalid", status_code=303)
    receipt = _insert_receipt(conn, user, business_id, customer_id, payment_method, currency or business["currency"], discount, tax_rate, notes, status, items)
    conn.commit()
    conn.close()

    if is_json:
        return JSONResponse(receipt, status_code=201)

    return RedirectResponse(url="/dashboard?created=1", status_code=303)


@app.get("/receipts", response_class=HTMLResponse)
async def list_receipts(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    search = (request.query_params.get("search") or "").strip().lower()
    status = (request.query_params.get("status") or "").strip().lower()
    conn = get_db()
    rows = conn.execute(
        "SELECT r.*, c.name AS customer_name FROM receipts r LEFT JOIN customers c ON c.id = r.customer_id WHERE r.user_id = ? ORDER BY r.id DESC",
        (user["email"],),
    ).fetchall()
    conn.close()
    user_receipts = [dict(row) for row in rows]
    if search:
        user_receipts = [
            r for r in user_receipts
            if search in str(r.get("receipt_number", "")).lower()
            or search in str(r.get("customer_name", "")).lower()
            or search in str(r.get("total", "")).lower()
        ]
    if status:
        user_receipts = [r for r in user_receipts if str(r.get("status", "")).lower() == status]
    return templates.TemplateResponse(
        request,
        "receipts.html",
        {"request": request, "receipts": user_receipts, "user": user, "search": search, "status": status},
    )


@app.get("/receipts/new", response_class=HTMLResponse)
async def new_receipt_page(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_db()
    business_rows = conn.execute("SELECT * FROM businesses WHERE user_id = ? ORDER BY id DESC", (user["email"],)).fetchall()
    customer_rows = conn.execute("SELECT * FROM customers WHERE user_id = ? ORDER BY id DESC", (user["email"],)).fetchall()
    settings_row = conn.execute("SELECT * FROM settings WHERE user_id = ?", (user["email"],)).fetchone()
    conn.close()
    user_businesses = [dict(row) for row in business_rows]
    user_customers = [dict(row) for row in customer_rows]
    settings = dict(settings_row) if settings_row else None
    default_currency = (
        (settings or {}).get("default_currency")
        or (user_businesses[0].get("currency") if user_businesses else "")
        or "USD"
    )
    return templates.TemplateResponse(
        request,
        "receipt_form.html",
        {
            "request": request,
            "user": user,
            "businesses": user_businesses,
            "customers": user_customers,
            "default_currency": default_currency,
        },
    )


@app.get("/receipts/{receipt_id}", response_class=HTMLResponse)
async def receipt_detail(receipt_id: int, request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_db()
    receipt_row = conn.execute("SELECT * FROM receipts WHERE id = ? AND user_id = ?", (receipt_id, user["email"])).fetchone()
    if not receipt_row:
        conn.close()
        return RedirectResponse(url="/receipts", status_code=303)
    business = conn.execute("SELECT * FROM businesses WHERE id = ? AND user_id = ?", (receipt_row["business_id"], user["email"])).fetchone()
    customer = conn.execute("SELECT * FROM customers WHERE id = ? AND user_id = ?", (receipt_row["customer_id"], user["email"])).fetchone()
    settings_row = conn.execute("SELECT * FROM settings WHERE user_id = ?", (user["email"],)).fetchone()
    conn.close()
    receipt = dict(receipt_row)
    receipt["items"] = json.loads(receipt["items"]) if receipt.get("items") else []
    settings = dict(settings_row) if settings_row else None
    theme = settings.get("theme") if settings else "classic"
    return templates.TemplateResponse(
        request,
        "receipt_detail.html",
        {"request": request, "receipt": receipt, "business": business, "customer": customer, "user": user, "theme": theme},
    )


@app.get("/receipts/{receipt_id}/pdf")
async def receipt_pdf(receipt_id: int, request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_db()
    receipt_row = conn.execute("SELECT * FROM receipts WHERE id = ? AND user_id = ?", (receipt_id, user["email"])).fetchone()
    if not receipt_row:
        conn.close()
        return RedirectResponse(url="/receipts", status_code=303)
    business = conn.execute("SELECT * FROM businesses WHERE id = ? AND user_id = ?", (receipt_row["business_id"], user["email"])).fetchone()
    customer = conn.execute("SELECT * FROM customers WHERE id = ? AND user_id = ?", (receipt_row["customer_id"], user["email"])).fetchone()
    conn.close()
    receipt = dict(receipt_row)
    receipt["items"] = json.loads(receipt["items"]) if receipt.get("items") else []
    pdf_bytes = build_receipt_pdf(receipt, dict(business) if business else None, dict(customer) if customer else None)
    filename = f"{receipt['receipt_number']}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/receipts/{receipt_id}/email")
async def email_receipt(receipt_id: int, request: Request, recipient: str = Form(...)):
    user = get_current_user(request)
    if not user:
        return {"detail": "Authentication required"}, 401
    conn = get_db()
    receipt_row = conn.execute("SELECT * FROM receipts WHERE id = ? AND user_id = ?", (receipt_id, user["email"])).fetchone()
    conn.close()
    if not receipt_row:
        return {"detail": "Receipt not found"}, 404
    return HTMLResponse(f"Email queued for {recipient} for receipt {dict(receipt_row)['receipt_number']}")


@app.get("/manifest.json")
async def manifest():
    return {
        "name": "ReceiptGen",
        "short_name": "ReceiptGen",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": "#0d6efd",
        "icons": [{"src": "/static/icon.png", "sizes": "192x192", "type": "image/png"}],
    }


@app.get("/analytics", response_class=HTMLResponse)
async def analytics_page(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_db()
    rows = conn.execute("SELECT * FROM receipts WHERE user_id = ?", (user["email"],)).fetchall()
    conn.close()
    receipts = [dict(row) for row in rows]
    analytics = {
        "receipt_count": len(receipts),
        "total_revenue": round(sum(r.get("total", 0.0) for r in receipts), 2),
        "average_receipt": round(sum(r.get("total", 0.0) for r in receipts) / len(receipts), 2) if receipts else 0.0,
    }
    return templates.TemplateResponse(request, "analytics.html", {"request": request, "user": user, **analytics})


@app.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_db()
    settings_row = conn.execute("SELECT * FROM settings WHERE user_id = ?", (user["email"],)).fetchone()
    conn.close()
    settings = dict(settings_row) if settings_row else None
    return templates.TemplateResponse(request, "settings.html", {"request": request, "user": user, "settings": settings})


@app.post("/settings")
async def save_settings(request: Request, theme: str = Form("classic"), default_currency: str = Form("USD"), display_name: str = Form("")):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_db()
    existing_settings = conn.execute("SELECT * FROM settings WHERE user_id = ?", (user["email"],)).fetchone()
    if existing_settings is None:
        conn.execute(
            "INSERT INTO settings (user_id, theme, default_currency, display_name) VALUES (?, ?, ?, ?)",
            (user["email"], theme, default_currency, display_name),
        )
    else:
        conn.execute(
            "UPDATE settings SET theme = ?, default_currency = ?, display_name = ? WHERE user_id = ?",
            (theme, default_currency, display_name, user["email"]),
        )
    conn.commit()
    conn.close()
    return RedirectResponse(url="/settings", status_code=303)


@app.post("/roles")
async def assign_role(request: Request):
    user = get_current_user(request)
    if not user:
        return {"detail": "Authentication required"}, 401
    if get_user_role(user["email"]) not in {"owner", "admin"}:
        return {"detail": "Forbidden"}, 403
    content_type = request.headers.get("content-type", "")
    if content_type.startswith("application/json"):
        payload = await request.json()
        email = payload.get("email", "")
        role = payload.get("role", "")
    else:
        form = await request.form()
        email = form.get("email", "")
        role = form.get("role", "")
    conn = get_db()
    existing = conn.execute("SELECT email FROM roles WHERE email = ?", (email,)).fetchone()
    if existing:
        conn.execute("UPDATE roles SET role = ? WHERE email = ?", (role, email))
    else:
        conn.execute("INSERT INTO roles (email, role) VALUES (?, ?)", (email, role))
    conn.commit()
    conn.close()
    return {"email": email, "role": role}


@app.get("/api/businesses")
async def api_businesses(request: Request):
    user = get_current_user(request)
    if not user:
        return {"detail": "Authentication required"}, 401
    conn = get_db()
    rows = conn.execute("SELECT * FROM businesses WHERE user_id = ? ORDER BY id DESC", (user["email"],)).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/api/receipts")
async def api_receipts(request: Request):
    user = get_current_user(request)
    if not user:
        return {"detail": "Authentication required"}, 401
    role = get_user_role(user["email"])
    if role not in {"owner", "staff", "accountant", "admin"}:
        return {"detail": "Forbidden"}, 403
    conn = get_db()
    rows = conn.execute("SELECT * FROM receipts WHERE user_id = ? ORDER BY id DESC", (user["email"],)).fetchall()
    conn.close()
    return [dict(row) for row in rows]
