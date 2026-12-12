"""Cartoon-Quatsch-Soundeffekte für den Taschenrechner."""

from __future__ import annotations

from dataclasses import dataclass
import io
import math
import struct
import threading
import wave
from typing import Callable

try:
    import winsound
except ImportError:  # pragma: no cover - Nicht-Windows-Umgebungen (z. B. Linux-CI)
    winsound = None  # type: ignore[assignment]

VALID_WAVEFORMS = frozenset({"sine", "triangle", "square", "wobble"})


@dataclass(frozen=True)
class CartoonSoundSpec:
    """Beschreibt einen synthetischen Cartoon-Soundeffekt über Verlauf und Wellenform."""

    start_freq: float
    end_freq: float
    duration_ms: int = 90
    waveform: str = "sine"
    vibrato_hz: float = 0.0
    vibrato_depth: float = 0.0


# Abwechslungsreiche Cartoon-Quatsch-Sounds (Plopps, Boings, Laser-Zaps, Rutschpfiffe)
# für alle Tasten des Taschenrechners.
CARTOON_SOUNDS: dict[str, CartoonSoundSpec] = {
    "0": CartoonSoundSpec(220.0, 620.0, duration_ms=85, waveform="sine"),
    "1": CartoonSoundSpec(260.0, 740.0, duration_ms=80, waveform="sine"),
    "2": CartoonSoundSpec(300.0, 820.0, duration_ms=80, waveform="sine"),
    "3": CartoonSoundSpec(340.0, 910.0, duration_ms=80, waveform="triangle"),
    "4": CartoonSoundSpec(380.0, 990.0, duration_ms=85, waveform="sine"),
    "5": CartoonSoundSpec(430.0, 1080.0, duration_ms=85, waveform="wobble", vibrato_hz=28.0, vibrato_depth=0.10),
    "6": CartoonSoundSpec(480.0, 1160.0, duration_ms=85, waveform="triangle"),
    "7": CartoonSoundSpec(520.0, 1240.0, duration_ms=85, waveform="sine"),
    "8": CartoonSoundSpec(570.0, 1340.0, duration_ms=85, waveform="wobble", vibrato_hz=32.0, vibrato_depth=0.12),
    "9": CartoonSoundSpec(620.0, 1460.0, duration_ms=90, waveform="sine"),
    ".": CartoonSoundSpec(920.0, 1580.0, duration_ms=55, waveform="sine"),
    "+": CartoonSoundSpec(360.0, 1220.0, duration_ms=105, waveform="triangle"),
    "-": CartoonSoundSpec(980.0, 260.0, duration_ms=110, waveform="sine"),
    "*": CartoonSoundSpec(1550.0, 210.0, duration_ms=115, waveform="square"),
    "/": CartoonSoundSpec(540.0, 680.0, duration_ms=120, waveform="wobble", vibrato_hz=38.0, vibrato_depth=0.22),
    "=": CartoonSoundSpec(280.0, 1040.0, duration_ms=175, waveform="wobble", vibrato_hz=24.0, vibrato_depth=0.18),
    "C": CartoonSoundSpec(520.0, 135.0, duration_ms=165, waveform="square", vibrato_hz=16.0, vibrato_depth=0.08),
    "⌫": CartoonSoundSpec(740.0, 240.0, duration_ms=75, waveform="triangle"),
}

DEFAULT_CARTOON_SOUND = CartoonSoundSpec(350.0, 880.0, duration_ms=85, waveform="sine")


def get_sound_spec_for_key(key: str) -> CartoonSoundSpec:
    """Liefert die Cartoon-Sound-Spezifikation für eine Taschenrechner-Taste."""
    return CARTOON_SOUNDS.get(key, DEFAULT_CARTOON_SOUND)


def _sample_waveform(phase: float, waveform: str) -> float:
    """Berechnet einen normierten Wellenform-Wert im Bereich [-1.0, 1.0]."""
    norm_phase = (phase / (2.0 * math.pi)) % 1.0
    if waveform == "sine":
        return math.sin(phase)
    if waveform == "triangle":
        return 4.0 * abs(norm_phase - 0.5) - 1.0
    if waveform == "square":
        # Leicht abgerundetes Rechtecksignal für klassischen Cartoon-Zap ohne zu harte Spitzen.
        raw_square = 1.0 if norm_phase < 0.5 else -1.0
        return 0.65 * raw_square + 0.35 * math.sin(phase)
    # "wobble": Grundton plus quatschige Oktav-Beimischung
    return 0.72 * math.sin(phase) + 0.28 * math.sin(2.0 * phase)


def generate_cartoon_wav(
    spec: CartoonSoundSpec,
    duration_ms: int | None = None,
    sample_rate: int = 22050,
    volume: float = 0.25,
) -> bytes:
    """Erzeugt einen Cartoon-Soundeffekt als PCM-WAV-Bytes im Speicher."""
    effective_duration_ms = spec.duration_ms if duration_ms is None else duration_ms
    if effective_duration_ms <= 0:
        raise ValueError("duration_ms muss größer als 0 sein.")
    if sample_rate <= 0:
        raise ValueError("sample_rate muss größer als 0 sein.")
    if not 0.0 <= volume <= 1.0:
        raise ValueError("volume muss zwischen 0.0 und 1.0 liegen.")
    if spec.start_freq <= 0 or spec.end_freq <= 0:
        raise ValueError("Frequenzen müssen größer als 0 sein.")
    if spec.waveform not in VALID_WAVEFORMS:
        raise ValueError(f"Unbekannte Wellenform: {spec.waveform}")

    num_samples = max(1, int(sample_rate * effective_duration_ms / 1000))
    # Kurze Ein- und Ausblendrampe (5 ms) verhindert hörbares Knacken an den Rändern.
    fade_samples = min(num_samples // 2, max(1, int(sample_rate * 0.005)))
    max_amplitude = 32767 * volume

    phase = 0.0
    pcm_frames = bytearray()
    for i in range(num_samples):
        progress = i / max(1, num_samples - 1)
        t = i / sample_rate

        # Sanfter Frequenzverlauf (Chirp/Sweep) plus optionales Cartoon-Vibrato.
        inst_freq = spec.start_freq + (spec.end_freq - spec.start_freq) * progress
        if spec.vibrato_hz > 0.0 and spec.vibrato_depth > 0.0:
            inst_freq *= 1.0 + spec.vibrato_depth * math.sin(2.0 * math.pi * spec.vibrato_hz * t)
        inst_freq = max(20.0, inst_freq)

        phase += 2.0 * math.pi * inst_freq / sample_rate
        raw_value = _sample_waveform(phase, spec.waveform)

        envelope = 1.0
        if i < fade_samples:
            envelope = i / fade_samples
        elif i >= num_samples - fade_samples:
            envelope = (num_samples - 1 - i) / fade_samples

        sample = int(max(-32768, min(32767, round(raw_value * max_amplitude * envelope))))
        pcm_frames.extend(struct.pack("<h", sample))

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(bytes(pcm_frames))
    return buffer.getvalue()


def _play_winsound_memory(wav_data: bytes) -> None:
    """Hilfsfunktion für die synchrone Speicher-Wiedergabe im Hintergrund-Thread."""
    if winsound is None:
        return
    try:
        winsound.PlaySound(wav_data, winsound.SND_MEMORY)
    except (OSError, RuntimeError):
        pass


def _default_play_backend(wav_data: bytes) -> None:
    """Spielt WAV-Daten unter Windows nicht-blockierend aus dem Speicher ab."""
    if winsound is None:
        return
    # winsound verbietet SND_MEMORY | SND_ASYNC; ein Daemon-Thread hält die GUI reaktionsschnell.
    try:
        winsound.PlaySound(None, winsound.SND_PURGE)
    except (OSError, RuntimeError):
        pass
    threading.Thread(
        target=_play_winsound_memory,
        args=(wav_data,),
        daemon=True,
    ).start()


class SoundPlayer:
    """Verwaltet zwischengespeicherte Cartoon-Tastentöne und deren Wiedergabe."""

    def __init__(
        self,
        enabled: bool = True,
        duration_ms: int | None = None,
        sample_rate: int = 22050,
        volume: float = 0.25,
        play_backend: Callable[[bytes], None] | None = None,
    ) -> None:
        self.enabled: bool = enabled
        self.duration_ms: int | None = duration_ms
        self.sample_rate: int = sample_rate
        self.volume: float = volume
        self._play_backend: Callable[[bytes], None] = (
            play_backend if play_backend is not None else _default_play_backend
        )
        # Alle Standard-Tastentöne vorab erzeugen, damit Klicks verzögerungsfrei bleiben
        # und asynchrone Wiedergabe stabile Puffer-Referenzen behält.
        self._wav_cache: dict[str, bytes] = {
            key: generate_cartoon_wav(
                spec,
                duration_ms=self.duration_ms,
                sample_rate=self.sample_rate,
                volume=self.volume,
            )
            for key, spec in CARTOON_SOUNDS.items()
        }

    def get_wav_for_key(self, key: str) -> bytes:
        """Gibt die zwischengespeicherten WAV-Daten für eine Taste zurück."""
        if key not in self._wav_cache:
            spec = get_sound_spec_for_key(key)
            self._wav_cache[key] = generate_cartoon_wav(
                spec,
                duration_ms=self.duration_ms,
                sample_rate=self.sample_rate,
                volume=self.volume,
            )
        return self._wav_cache[key]

    def set_enabled(self, enabled: bool) -> None:
        """Aktiviert oder deaktiviert die Soundausgabe."""
        self.enabled = enabled

    def toggle(self) -> bool:
        """Schaltet die Soundausgabe um und gibt den neuen Zustand zurück."""
        self.enabled = not self.enabled
        return self.enabled

    def play_key(self, key: str) -> bool:
        """Spielt den Tastenton für die angegebene Taste ab."""
        if not self.enabled:
            return False
        wav_data = self.get_wav_for_key(key)
        try:
            self._play_backend(wav_data)
            return True
        except (OSError, RuntimeError):
            # Fehlende Audio-Hardware darf die Taschenrechner-Bedienung nicht blockieren.
            return False
