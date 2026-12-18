import socket
import threading
from typing import Callable, Optional

from audio import AudioEngine

DEFAULT_PORT = 5005
BUFFER_SIZE = 4096


class WalkieNetwork:
    def __init__(
        self,
        audio_engine: AudioEngine,
        peer_ip: str,
        listen_ip: str = "0.0.0.0",
        listen_port: int = DEFAULT_PORT,
        peer_port: int = DEFAULT_PORT,
        on_status_change: Optional[Callable[[str], None]] = None,
    ):
        self.audio = audio_engine
        self.peer_ip = peer_ip
        self.listen_ip = listen_ip
        self.listen_port = listen_port
        self.peer_port = peer_port
        self.on_status_change = on_status_change

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.settimeout(0.2)  # مهلة قصيرة حتى يستجيب خيط الاستقبال للإغلاق أو تغيير الحالة بسرعة

        self._running = False
        self._mode = "LISTEN"  # "LISTEN" أو "TALK"
        self._lock = threading.Lock()
        self._send_thread: Optional[threading.Thread] = None
        self._recv_thread: Optional[threading.Thread] = None

    def _notify(self, message: str) -> None:
        if self.on_status_change:
            self.on_status_change(message)

    def set_mode(self, new_mode: str) -> None:
        """
        التبديل بين وضع الاستقبال (LISTEN) ووضع الإرسال (TALK).
        """
        new_mode = new_mode.upper()
        if new_mode not in ("LISTEN", "TALK"):
            return

        with self._lock:
            if self._mode == new_mode:
                return
            self._mode = new_mode

        # إيقاف أي تشغيل صوتي سابق عند التبديل لتفادي التداخل
        self.audio.stop()
        self._notify(f"MODE: {new_mode}")

    def get_mode(self) -> str:
        with self._lock:
            return self._mode

    def start(self) -> None:
        """
        ربط المقبس وتشغيل خيطي الإرسال والاستقبال في الخلفية.
        """
        if self._running:
            return

        self.sock.bind((self.listen_ip, self.listen_port))
        self._running = True
        self._notify(f"Listening on {self.listen_ip}:{self.listen_port} -> Target {self.peer_ip}:{self.peer_port}")

        self._send_thread = threading.Thread(target=self._send_loop, daemon=True)
        self._recv_thread = threading.Thread(target=self._receive_loop, daemon=True)

        self._send_thread.start()
        self._recv_thread.start()

    def _send_loop(self) -> None:
        """
        يقرأ الصوت من المايك ويرسله عبر UDP فقط عندما يكون الوضع TALK.
        """
        while self._running:
            if self.get_mode() != "TALK":
                threading.Event().wait(0.05)
                continue

            try:
                chunk = self.audio.record_chunk()
                if self.get_mode() == "TALK" and chunk:
                    self.sock.sendto(chunk, (self.peer_ip, self.peer_port))
            except OSError as exc:
                if self._running:
                    self._notify(f"Send error: {exc}")
                break

    def _receive_loop(self) -> None:
        """
        يستقبل حزم UDP الصوتية ويشغّلها فقط عندما يكون الوضع LISTEN.
        """
        while self._running:
            try:
                data, _ = self.sock.recvfrom(BUFFER_SIZE)
            except socket.timeout:
                continue
            except OSError as exc:
                if self._running:
                    self._notify(f"Receive error: {exc}")
                break

            if self.get_mode() == "LISTEN" and data:
                self.audio.play_chunk(data)

    def stop(self) -> None:
        """
        إيقاف الخيوط وإغلاق مقبس UDP بأمان.
        """
        self._running = False
        self.audio.stop()
        try:
            self.sock.close()
        except OSError:
            pass
        self._notify("Disconnected")
