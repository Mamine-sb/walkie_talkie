<p align="center">
  <img src="image/logo.png" alt="Walkie-Talkie logo" width="900">
</p>

# Walkie-Talkie (Half-Duplex UDP VoIP)

A lightweight, cross-platform **Half-Duplex (Walkie-Talkie)** voice communication tool written in **Python**. It is launched from the **Terminal** on **Linux** or **PowerShell** on **Windows** and opens a compact control window for switching between **LISTEN** and **TALK** modes.

> **Status:** Tested and working on Linux, designed for smooth portability to Windows and lightweight hardware.

## Overview

- **UDP Audio Streaming:** Sends raw PCM audio chunks (`16000 Hz`, `Mono`, `int16`) over `UDP` sockets for low-latency voice exchange.
- **Half-Duplex Operation:** Operates in either **LISTEN** mode (microphone muted, incoming audio played) or **TALK** mode (microphone active, outgoing audio sent), helping reduce feedback/echo and keeping resource usage low.
- **Networking & Layer 2 Context:** Useful for testing real-time audio traffic across a local area network (`LAN`) and demonstrating networking concepts alongside Layer 2 access and security discussions.

## Project Structure

- `main.py`: CLI entry point that parses arguments, initializes components, and launches the control window.
- `audio.py`: Captures microphone input and plays received audio using `sounddevice` and `numpy`.
- `network.py`: Manages the `UDP` socket, send/receive threads, and `LISTEN / TALK` state transitions.
- `ui.py`: Lightweight `tkinter` control window with mode toggling, keyboard shortcuts, and status display.
- `requirements.txt`: Python package dependencies.
- `README.md`: Project documentation and setup instructions.

## Requirements

- Python 3.9+
- A working microphone and speakers
- Both computers on the same local network (LAN)

## Setup and Usage

### 1. Linux (Terminal)

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip python3-tk portaudio19-dev

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Local loopback test
python3 main.py --ip 127.0.0.1 --port 5005

# Connect to another peer on the LAN
python3 main.py --ip <PEER_IP> --port 5005
```

### 2. Windows (PowerShell)

Install Python from [python.org](https://www.python.org/downloads/) and tick **"Add Python to PATH"** during setup. Then:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Connect to another peer on the LAN
python main.py --ip <PEER_IP> --port 5005
```

If PowerShell blocks the activation script, run this once and retry:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 3. Firewall

Allow Python (or UDP port `5005`) through the firewall on both computers, otherwise no audio will be received.

## Quick Start (copy & paste)

Download the project with **Code → Download ZIP** (or `git clone`), open a terminal in the project folder, then run:

**Linux**

```bash
sudo apt update && sudo apt install -y python3-venv python3-pip python3-tk portaudio19-dev
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 main.py --ip <PEER_IP> --port 5005
```

**Windows (PowerShell)**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py --ip <PEER_IP> --port 5005
```

> Replace `<PEER_IP>` with the IP address of the other computer (e.g. `192.168.1.50`). Use `127.0.0.1` to test on a single machine.
...


## Troubleshooting

**`RuntimeError: NumPy was built with baseline optimizations (X86_V2)`**
Your CPU (or virtual machine) is too old for the latest NumPy. Install an older version:
```bash
pip install "numpy<2"
```

## Interface

<p align="center">
  <img src="image/interface.png" alt="Walkie-Talkie control window" width="900">
</p>
