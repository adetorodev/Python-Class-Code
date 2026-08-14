# 📋 QR Attendance Tracker

An automated attendance/check-in system that registers employees,
generates unique QR codes, scans them with a webcam, validates them
against a SQLite database and records attendance while preventing
duplicate check-ins for the same day.

## Project Structure

```
attendance_tracker/
│
├── main.py
├── database.py
├── attendance_service.py
├── employee_service.py
├── qrcode_generator.py
├── qr_scanner.py
├── attendance.db
├── qrcodes/
│   ├── EMP001.png
│   ├── EMP002.png
│   └── EMP003.png
├── requirements.txt
└── ui/
    └── main_window.py
```

## Features

- ✅ Register employees (ID, name, department, email)
- ✅ Generate unique QR codes per employee
- ✅ Scan QR codes with a webcam (OpenCV + pyzbar)
- ✅ Validate QR against the database
- ✅ Record attendance with date + time
- ✅ Prevent duplicate check-ins for the same day
- ✅ View today's attendance and registered employees

## Required Libraries

```bash
pip install -r requirements.txt
```

On Linux, `pyzbar` also needs the **zbar** shared library:

```bash
sudo apt install libzbar0
```

## Usage

```bash
python main.py
```

1. **Register Employee** tab — add employees and generate their QR codes.
2. Print/distribute the QR images from the `qrcodes/` folder.
3. **Attendance** tab — click **Scan QR** and hold the QR code to the webcam.

## Database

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

CREATE TABLE attendance
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id TEXT,
    attendance_date TEXT,
    attendance_time TEXT,
    status TEXT,
    FOREIGN KEY(employee_id) REFERENCES employees(employee_id)
);
```

## How It Works

```text
Register Employee
       │
       ▼
Generate QR Code  ───►  qrcodes/EMP001.png
       │
       ▼
Scan QR (webcam)
       │
       ▼
Validate against DB
       │
       ▼
Record attendance   ── duplicate check prevents double check-ins
```

### QR Payload

QR codes store structured JSON so the scanner can show extra information
while using `employee_id` as the authoritative identifier:

```json
{
  "employee_id": "EMP001",
  "name": "John Doe",
  "company": "ABC Ltd"
}
```