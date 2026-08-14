"""
Generate QR Codes for employees.

Stores the employee ID as the payload so the scanner can validate
against the database.
"""

import json
import os

import qrcode


QR_DIR = "qrcodes"


def generate_qr(employee_id, name="", company=""):
    """
    Generate a QR image for an employee.

    Args:
        employee_id (str): Unique employee identifier.
        name (str, optional): Employee name embedded in the QR.
        company (str, optional): Company name embedded in the QR.

    Returns:
        str: Path to the saved PNG file.
    """
    os.makedirs(QR_DIR, exist_ok=True)

    # Structured payload (recommended) so the scanner can show extra info
    payload = json.dumps(
        {
            "employee_id": employee_id,
            "name": name,
            "company": company,
        }
    )

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4,
    )

    qr.add_data(payload)
    qr.make(fit=True)

    image = qr.make_image(fill_color="black", back_color="white")

    path = os.path.join(QR_DIR, f"{employee_id}.png")
    image.save(path)
    return path