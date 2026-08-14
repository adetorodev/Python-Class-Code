# QR Attendance Tracker — How to Use

Register employees, generate unique QR codes, scan them with a webcam and
record attendance (with duplicate check-in prevention).

## Requirements

- Python 3.10+
- PyQt6
- A webcam

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

On Linux, `pyzbar` also needs the **zbar** shared library:

```bash
sudo apt install libzbar0
```

## 2. Run the App

```bash
python main.py
```

## 3. How to Use

### Register an employee

1. **Register Employee** tab
2. Fill in: Employee ID (e.g. `EMP001`), First Name, Last Name, Department, Email
3. Click **Register Employee** (or **Save & Generate QR** to do both)
4. The QR code appears as a preview and is saved to `qrcodes/EMP001.png`

### Print / distribute QR codes

All QR images are saved in the `qrcodes/` folder. Print them or send them to
employees.

### Take attendance

1. Open the **Attendance** tab
2. Click **📷 Scan QR** — a webcam window opens
3. Hold an employee's QR code up to the camera
4. Result message:
   - **Success** → attendance recorded
   - **Duplicate** → already checked in today
   - **Unknown** → QR belongs to an unregistered employee

### View data

- **Attendance** tab → today's present list and count
- **Employees** tab → all registered employees

## 4. How It Works

- QR payload is JSON: `{"employee_id": "EMP001", "name": "...", "company": "..."}`
- Attendance uses the `employee_id` as the authoritative key
- Duplicate check: one check-in per employee per day

## 5. Troubleshooting

| Problem                       | Fix                                                        |
| ----------------------------- | ---------------------------------------------------------- |
| `No module named 'pyzbar'`    | `pip install pyzbar`                                       |
| `Unable to load zbar library` | `sudo apt install libzbar0` (Linux)                        |
| Camera window opens but no scan | Good lighting; hold QR flat & steady                    |
| `No QR code detected`         | Press `q` to close camera, reposition, retry               |
| No camera found               | Check webcam permission / another PC with webcam           |