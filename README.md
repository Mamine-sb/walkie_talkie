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


## Using It Over the Internet

By default the tool works on a local network. Private addresses such as `192.168.x.x` cannot be reached from another network, and routers block incoming UDP packets. The easiest and safest solution is a VPN that puts both computers on the same virtual network.

### Option 1: VPN (recommended)

Example with [Tailscale](https://tailscale.com). ZeroTier or WireGuard work as well.

1. Install the VPN on **both** computers and sign in. If the other computer belongs to someone else, use the VPN's invite or device-sharing feature.
   - Linux: `curl -fsSL https://tailscale.com/install.sh | sh` then `sudo tailscale up`
   - Windows: download the installer from tailscale.com
2. Get the VPN address of each computer:
   ```bash
   tailscale ip -4
   ```
3. Run the app with the **other** computer's VPN address:
   ```bash
   python3 main.py --ip <PEER_VPN_IP> --port 5005
   ```

### Option 2: Port forwarding (not recommended)

Forward UDP port `5005` on both routers to the computer running the app, and use the other side's public IP in `--ip`. It does not work behind CGNAT, the public IP can change, and it exposes the port to the whole Internet without authentication or encryption.

### Tips for Internet use

- Set `BLOCK_SIZE = 512` in `audio.py`. Smaller packets (1024 bytes) avoid IP fragmentation, and fragmented packets are often dropped on Internet paths and inside VPN tunnels.
- Expect more delay and some choppy audio: UDP does not retransmit lost packets.
- Allow UDP port `5005` in the firewall on both computers.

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

## How It Works

<p align="center">
  <img src="image/how-it-works.png" alt="Voice path between two computers" width="700">
</p>

There is no server: both computers run the same program, and each one is given the other's IP address with `--ip`. The audio is cut into small chunks, and each chunk travels in its own UDP packet.

1. **Capture:** in **TALK** mode, `audio.py` records 1024 samples (about 64 ms) from the microphone at 16 kHz, mono, 16-bit, which is 2048 bytes.
2. **Send:** `network.py` sends the chunk with `sendto()` to `<PEER_IP>:5005`.
3. **Receive:** the other computer, in **LISTEN** mode, gets it with `recvfrom()`.
4. **Play:** `audio.py` plays the chunk on the speaker.

In TALK mode incoming packets are ignored, and in LISTEN mode nothing is sent, so only one side speaks at a time (half-duplex). Both computers must use the same port.

### What happens on the network

For every packet:

- **UDP** adds the source and destination ports (`5005`). There is no handshake, no acknowledgement and no retransmission: latency is low, but a lost packet stays lost.
- **IP** adds the source and destination addresses (for example `192.168.1.10` → `192.168.1.20`).
- **Layer 2:** the sender asks "who has 192.168.1.20?" with an **ARP** broadcast, learns the MAC address of the peer, and sends the frame. The switch or Wi-Fi router forwards it using its MAC table. On a LAN the traffic never leaves the local network.
- The receiving computer delivers the data to the program bound to UDP port `5005`.

With the default settings this is about 32 KB/s (roughly 256 kbit/s) in one direction, around 15 packets per second.

> **Security note:** the audio is neither encrypted nor authenticated. Anyone on the same network can capture it (for example with Wireshark and the filter `udp.port == 5005`) or send packets to your port. Use it on trusted networks only.

