# Port Monitor - Matrix Style

<img width="692" height="694" alt="Screenshot 2026-03-29 at 3 09 49 PM" src="https://github.com/user-attachments/assets/0c13574c-5832-4d1f-89e2-89751c5d0709" />

A lightweight macOS desktop widget that displays all listening TCP ports in real-time and lets you kill processes with a click. Built with Python and tkinter — no external dependencies.

![Python](https://img.shields.io/badge/Python-3.8+-green?style=flat-square)
![macOS](https://img.shields.io/badge/macOS-only-black?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-brightgreen?style=flat-square)

## Features

- **Real-time port monitoring** — auto-refreshes every 3 seconds
- **Matrix-style UI** — black background, green text, rain animation
- **Filter/search** — instantly filter by port, PID, process name, user, or address
- **Kill by port** — enter one or more ports (comma-separated) to kill
- **Right-click context menu** — Kill (SIGTERM), Force Kill (SIGKILL), Copy Port, Copy PID
- **Multi-select** — select and kill multiple processes at once
- **Always-on-top** — floats above other windows as a desktop widget
- **Draggable** — drag the title bar to reposition anywhere on screen
- **Sudo support** — automatically prompts for admin password when needed
- **Zero dependencies** — uses only Python standard library (tkinter + lsof)

## Screenshot

```
╔══════════════════════════════════════════════╗
║  >>> PORT MONITOR <<<         [SCAN] [EXIT]  ║
╠══════════════════════════════════════════════╣
║  grep> _______________                       ║
║  kill> ________ [KILL]  (comma-separated)    ║
╠══════════════════════════════════════════════╣
║  PORT    PID    PROCESS      USER    ADDRESS ║
║  3000    1234   node         harsha  *       ║
║  5000    567    ControlCe    harsha  *       ║
║  6379    890    redis-ser    harsha  127.0.0.1║
║  8080    1122   python3      harsha  *       ║
╠══════════════════════════════════════════════╣
║  [4 ACTIVE PORTS] // auto-refresh: 3s       ║
╚══════════════════════════════════════════════╝
```

## Requirements

- **macOS** (uses `lsof` for port scanning)
- **Python 3.8+** (pre-installed on macOS)
- **tkinter** (included with Python on macOS)

Verify you have everything:

```bash
python3 --version
python3 -c "import tkinter; print('tkinter OK')"
```

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/PortWidget.git
cd PortWidget
```

## Usage

### Run directly

```bash
python3 port_widget.py
```

### Or double-click

Make `start.command` executable (one time), then double-click it in Finder:

```bash
chmod +x start.command
```

### Auto-start on login (optional)

Copy the launch agent and load it:

```bash
cp com.harsha.portwidget.plist ~/Library/LaunchAgents/
# Edit the plist to update the path to where you cloned the repo:
# nano ~/Library/LaunchAgents/com.harsha.portwidget.plist

launchctl load ~/Library/LaunchAgents/com.harsha.portwidget.plist
```

To disable auto-start:

```bash
launchctl unload ~/Library/LaunchAgents/com.harsha.portwidget.plist
```

## How to use

| Action | How |
|---|---|
| **Filter ports** | Type in the `grep>` field — filters by port, PID, process, user, or address |
| **Kill by port number** | Type port(s) in `kill>` field (e.g. `3000` or `3000,8080`) and press Enter or click [KILL] |
| **Kill from list** | Right-click a row → "Kill (SIGTERM)" or "Force Kill (SIGKILL)" |
| **Kill multiple** | Hold Cmd/Shift to select multiple rows, then right-click → Kill |
| **Copy port/PID** | Right-click a row → "Copy Port" or "Copy PID" |
| **Move widget** | Drag the title bar |
| **Refresh manually** | Click [SCAN] |

## Project structure

```
PortWidget/
├── port_widget.py                  # The widget (single file, no dependencies)
├── start.command                   # Double-click launcher for Finder
├── com.harsha.portwidget.plist     # LaunchAgent for auto-start on login
└── README.md
```

## License

MIT — use it however you want.
