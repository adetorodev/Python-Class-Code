# 🖥️ Desktop Remote Shutdown Controller (Windows)

A remote controller + agent that lets you **shutdown, restart, log off, lock,
hibernate or sleep a Windows PC** over the network, protected by a shared
password.

```
DesktopRemoteShutdownController/
│
├── main.py              # Windows controller GUI (sends commands)
├── server.py            # Windows remote agent (listens for commands)
├── windows_control.py   # Windows power management
├── security.py          # Authentication
├── config.py            # Settings (host, port, password)
│
└── logs/
    └── activity.log
```

## Features

| Action            | Command                                    |
| ----------------- | ------------------------------------------ |
| Shutdown          | `shutdown /s /t 0`                         |
| Restart           | `shutdown /r /t 0`                         |
| Log out           | `shutdown /l`                              |
| Cancel shutdown   | `shutdown /a`                              |
| Hibernate         | `shutdown /h`                              |
| Lock workstation  | `rundll32.exe user32.dll,LockWorkStation`  |
| Sleep             | `rundll32.exe powrprof.dll,SetSuspendState 0,1,0` |

- Detects Windows OS before running any command
- Password protected (constant-time comparison)
- No external packages — only the Python standard library
- Works on Windows 10 / 11

## Installation

No external packages required. Uses only:

```
socket
tkinter
subprocess
platform
os
```

All included with Python.

## How It Works

```
Controller PC                       Target PC (Windows)
--------------                      -------------------
main.py  ──password|command──►     server.py
                                      │
                                      ├─ authenticate(password)
                                      ├─ execute(command)
                                      └─ respond Success / Access Denied
```

## Usage

### 1. Target PC (the computer to control)

Open **Command Prompt as Administrator**:

```powershell
python server.py
```

Allow Python through **Windows Defender Firewall** when prompted
(allow private network access).

### 2. Controller PC

Open `config.py` and set `SERVER_HOST` to the target PC's IP address:

```python
SERVER_HOST = "192.168.1.50"
```

Then run:

```powershell
python main.py
```

Enter the password (default `admin123`) and press an action button.

## Changing the Password

Edit `config.py`:

```python
AGENT_PASSWORD = "your-secret-password"
```

Both the server and controller use the same value.

## Security Notes

This project uses a simple shared-password scheme for learning purposes.
Commands are sent over plain TCP. For a production / enterprise version:

- Use a **JWT token + AES encryption + TLS socket** instead of a plain password
- Install the agent as a **Windows Service** (pywin32) so it auto-starts
- Add an admin dashboard (FastAPI + PostgreSQL) to manage many machines
