import numpy as np
import sounddevice as sd

# إعدادات صوتية خفيفة ومناسبة للاتصال الصوتي عبر الشبكة
SAMPLE_RATE = 16000      # 16 كيلوهرتز: واضح للصوت البشري وخفيف على الشبكة والمعالج
CHANNELS = 1             # قناة واحدة (Mono) لتقليل حجم البيانات إلى النصف
BLOCK_SIZE = 1024        # عدد العينات في كل دفعة صوتية (توازن جيد بين السلاسة والتأخير)
DTYPE = "int16"          # عينات صحيحة 16-bit توفر حجماً صغيراً مقارنة بـ float64


class AudioEngine:
    def __init__(
        self,
        sample_rate: int = SAMPLE_RATE,
        channels: int = CHANNELS,
        block_size: int = BLOCK_SIZE,
    ):
        self.sample_rate = sample_rate
        self.channels = channels
        self.block_size = block_size

    def record_chunk(self) -> bytes:
        """
        تلتقط دفعة صوتية واحدة من الميكروفون وتحولها إلى bytes جاهزة للإرسال عبر UDP.
        """
        recording = sd.rec(
            frames=self.block_size,
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype=DTYPE,
            blocking=True,
        )
        return recording.tobytes()

    def play_chunk(self, audio_bytes: bytes) -> None:
        """
        تستقبل بيانات صوتية بصيغة bytes وتشغلها في السماعة.
        """
        if not audio_bytes:
            return

        audio_array = np.frombuffer(audio_bytes, dtype=DTYPE)
        # إعادة تشكيل المصفوفة لتتوافق مع عدد القنوات (مثلاً عمود واحد لـ Mono)
        if self.channels > 1:
            audio_array = audio_array.reshape(-1, self.channels)

        sd.play(audio_array, samplerate=self.sample_rate, blocking=True)

    def stop(self) -> None:
        """
        توقف أي تشغيل صوتي جاري فوراً عند التبديل أو الخروج.
        """
        sd.stop()
