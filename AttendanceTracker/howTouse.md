# AttendanceTracker — Project Overview

A QR-code attendance system. Employees are registered, get a unique QR code,
and check in by scanning the QR with a webcam.

## Projects in this folder

| Project            | Folder          | Type        | How to use                      |
| ------------------ | --------------- | ----------- | ------------------------------- |
| QR Attendance      | `basic/`        | PyQt6 GUI   | → [`basic/howTouse.md`](basic/howTouse.md) |

## Shared notes

- Both machines need Python 3.10+
- `pyzbar` requires the **zbar** system library on Linux:

  ```bash
  sudo apt install libzbar0
  ```

- Scanning requires a working webcam.