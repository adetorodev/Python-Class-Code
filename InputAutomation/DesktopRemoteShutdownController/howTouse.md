# Desktop Remote Shutdown Controller — How to Use

Remotely **shutdown / restart / log off / lock / sleep / hibernate** a Windows PC
over the network using a password-protected socket agent.

> This project is **Windows-specific**. Run the server on a Windows PC.

## Requirements

- Python 3.8+ (Windows 10 / 11)
- No external packages — only the Python standard library

## Setup

Two machines involved:

- **Target PC** — runs the agent (`server.py`)
- **Controller PC** — runs the GUI (`main.py`)

### 1. Target PC (the computer you want to control)

```powershell
python server.py
```

- Run it **as Administrator** (right-click → Run as administrator)
- When Windows Defender Firewall prompts, **Allow** Python on **Private** networks
- You should see: `Windows Remote Agent Started...`

### 2. Controller PC

Open `config.py` and set the target PC's IP address:

```python
SERVER_HOST = "192.168.1.50"   # change to the target's IP
```

Run:

```powershell
python main.py
```

## How to Use

1. Type the password in the controller GUI (default `admin123`)
2. Click an action button:

| Button          | What it does                 |
| --------------- | ---------------------------- |
| Shutdown        | Shuts the PC down            |
| Restart         | Restarts the PC              |
| Logout          | Logs out the current user    |
| Lock PC         | Locks the workstation        |
| Sleep           | Puts the PC to sleep         |
| Hibernate       | Hibernates the PC            |
| Cancel Shutdown | Cancels a pending shutdown   |

3. A message box shows the server's response (`Success` / `Access Denied`)

## Changing the Password

Edit `config.py` on **both** machines:

```python
AGENT_PASSWORD = "your-secret-password"
```

## Troubleshooting

| Problem                        | Fix                                                                 |
| ------------------------------ | ------------------------------------------------------------------- |
| `Connection refused`           | Server not running, wrong IP, or firewall blocking port `5000`       |
| `Access Denied`                | Wrong password — check `AGENT_PASSWORD` on both sides               |
| Cannot run as admin            | Right-click the terminal → **Run as administrator**                 |
| Commands do nothing on Linux   | Expected — this project only executes on Windows                    |