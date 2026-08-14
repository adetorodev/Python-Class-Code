A QR code attendance system is one of the most common ways to automate check-ins. The general workflow is:

1. Register each employee/student.
2. Generate a unique QR code for each person.
3. Print or distribute the QR code.
4. Scan the QR code with a webcam.
5. Validate the QR code against the database.
6. Record attendance if valid.
7. Prevent duplicate check-ins for the same day.

---

# Updated Project Structure

```text
attendance_tracker/
│
├── main.py
├── database.py
├── attendance_service.py
├── employee_service.py
│
├── qrcode_generator.py
├── qr_scanner.py
│
├── attendance.db
│
├── qrcodes/
│   ├── EMP001.png
│   ├── EMP002.png
│   └── EMP003.png
│
└── ui/
    └── main_window.py
```

---

# Required Libraries

```bash
pip install qrcode
pip install pillow
pip install opencv-python
pip install pyzbar
```

If you're on Linux, `pyzbar` also requires the **zbar** shared library installed through your package manager.

---

# Updated Database

Instead of identifying someone only by name, use an employee ID.

```sql
CREATE TABLE employees
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    employee_id TEXT UNIQUE,

    first_name TEXT,

    last_name TEXT,

    department TEXT,

    email TEXT
);
```

Attendance table:

```sql
CREATE TABLE attendance
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    employee_id TEXT,

    attendance_date TEXT,

    attendance_time TEXT,

    status TEXT,

    FOREIGN KEY(employee_id)
        REFERENCES employees(employee_id)
);
```

---

# Generate Employee QR Code

`qrcode_generator.py`

```python
"""
Generate QR Codes for employees.
"""

import qrcode


def generate_qr(employee_id):
    """
    Generate a QR image for an employee.

    Args:
        employee_id (str): Unique employee identifier.
    """

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4,
    )

    qr.add_data(employee_id)

    qr.make(fit=True)

    image = qr.make_image(fill_color="black", back_color="white")

    image.save(f"qrcodes/{employee_id}.png")
```

Usage:

```python
generate_qr("EMP001")
```

Produces:

```
qrcodes/
    EMP001.png
```

---

# QR Scanner

`qr_scanner.py`

```python
"""
Scan QR codes using a webcam.
"""

import cv2

from pyzbar.pyzbar import decode


def scan_qr():
    """
    Scan a QR code and return its value.

    Returns:
        str | None
    """

    camera = cv2.VideoCapture(0)

    while True:

        success, frame = camera.read()

        if not success:
            break

        decoded = decode(frame)

        for qr in decoded:

            employee_id = qr.data.decode("utf-8")

            camera.release()

            cv2.destroyAllWindows()

            return employee_id

        cv2.imshow("QR Scanner", frame)

        if cv2.waitKey(1) == ord("q"):

            break

    camera.release()

    cv2.destroyAllWindows()

    return None
```

---

# Record Attendance After Scan

```python
employee_id = scan_qr()

if employee_id:

    attendance_service.mark_attendance(employee_id)

else:

    print("No QR Code detected.")
```

---

# Prevent Duplicate Attendance

Before inserting attendance:

```python
cursor.execute(
    """
    SELECT id
    FROM attendance
    WHERE employee_id=?
    AND attendance_date=?
    """,
    (
        employee_id,
        today,
    ),
)

exists = cursor.fetchone()

if exists:

    print("Attendance already recorded.")

    return
```

Otherwise:

```python
cursor.execute(
    """
    INSERT INTO attendance
    (
        employee_id,
        attendance_date,
        attendance_time,
        status
    )
    VALUES (?, ?, ?, ?)
    """,
    (
        employee_id,
        today,
        time_now,
        "Present",
    ),
)
```

---

# Add a PyQt Button

```python
self.scan_button = QPushButton("Scan QR")

self.scan_button.clicked.connect(self.scan_attendance)
```

```python
def scan_attendance(self):
    """
    Scan a QR code and record attendance.
    """

    employee_id = scan_qr()

    if employee_id:

        self.service.mark_attendance(employee_id)

        self.load_table()

        QMessageBox.information(
            self,
            "Success",
            "Attendance recorded.",
        )

    else:

        QMessageBox.warning(
            self,
            "Failed",
            "No QR code detected.",
        )
```

---

# Recommended QR Payload

Instead of storing only:

```
EMP001
```

store structured data:

```json
{
  "employee_id":"EMP001",
  "name":"John Doe",
  "company":"ABC Ltd"
}
```

Your scanner can then parse the JSON and use the `employee_id` as the authoritative identifier while optionally displaying the embedded information.

---
