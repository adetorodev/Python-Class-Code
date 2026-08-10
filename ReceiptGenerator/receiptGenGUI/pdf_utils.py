"""PDF receipt builder — mirrors the design of the web app's receipt_pdf."""
import os


def _import_fpdf():
    try:
        from fpdf import FPDF
    except ImportError:
        raise RuntimeError(
            "The 'fpdf2' package is required to generate PDFs. "
            "Install it with:  pip install -r requirements.txt  or:  pip install fpdf2"
        )
    return FPDF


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

    FPDF = _import_fpdf()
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


def write_receipt_pdf(path, receipt, business=None, customer=None):
    data = build_receipt_pdf(receipt, business, customer)
    with open(path, "wb") as file:
        file.write(data)
    return path


def open_with_default(pdf_path):
    import platform
    import subprocess

    if os.name == "nt":
        os.startfile(pdf_path)  # noqa: S606
    elif platform.system() == "Darwin":
        subprocess.run(["open", pdf_path], check=False)
    else:
        subprocess.run(["xdg-open", pdf_path], check=False)