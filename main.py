import argparse
import sys

from audio import AudioEngine
from network import DEFAULT_PORT, WalkieNetwork
from ui import WalkieUI


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Lightweight Half-Duplex UDP Walkie-Talkie (CLI + GUI)"
    )
    parser.add_argument(
        "--ip",
        required=True,
        help="Target peer IP address (e.g., 192.168.1.20 or 127.0.0.1 for local test)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"UDP port to use for listening and sending (default: {DEFAULT_PORT})",
    )
    parser.add_argument(
        "--listen-ip",
        default="0.0.0.0",
        help="Local IP interface to bind on (default: 0.0.0.0)",
    )
    return parser.parse_args()


def print_terminal_status(message: str) -> None:
    print(f"[Walkie-Talkie] {message}", flush=True)


def main() -> None:
    args = parse_args()

    print_terminal_status(f"Starting with peer={args.ip}:{args.port} on {args.listen_ip}:{args.port}")
    print_terminal_status("Opening control window... (Press Space/M to toggle TALK/LISTEN, Q to quit)")

    audio_engine = AudioEngine()
    network = WalkieNetwork(
        audio_engine=audio_engine,
        peer_ip=args.ip,
        listen_ip=args.listen_ip,
        listen_port=args.port,
        peer_port=args.port,
        on_status_change=print_terminal_status,
    )
    app_ui = WalkieUI(network=network, peer_ip=args.ip, port=args.port)

    try:
        app_ui.run()
    except KeyboardInterrupt:
        print_terminal_status("Interrupted by user (Ctrl+C).")
    finally:
        network.stop()
        print_terminal_status("Stopped cleanly.")


if __name__ == "__main__":
    sys.exit(main())
