"""Telefon-Tastentöne (DTMF-Soundeffekte) für den Taschenrechner."""

from __future__ import annotations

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


# Standard-ITU-T-DTMF-Frequenzpaare (Tiefton, Hochton) in Hz sowie
# ergänzende Telefontöne für weitere Taschenrechner-Tasten.
DTMF_FREQUENCIES: dict[str, tuple[float, float]] = {
    "1": (697.0, 1209.0),
    "2": (697.0, 1336.0),
    "3": (697.0, 1477.0),
    "4": (770.0, 1209.0),
    "5": (770.0, 1336.0),
    "6": (770.0, 1477.0),
    "7": (852.0, 1209.0),
    "8": (852.0, 1336.0),
    "9": (852.0, 1477.0),
    "*": (941.0, 1209.0),
    "0": (941.0, 1336.0),
    ".": (941.0, 1477.0),
    "/": (697.0, 1633.0),
    "-": (770.0, 1633.0),
    "+": (852.0, 1633.0),
    "=": (941.0, 1633.0),
    "C": (587.0, 1109.0),
    "⌫": (622.0, 1175.0),
}

DEFAULT_FREQUENCIES: tuple[float, float] = (800.0, 1200.0)


def get_frequencies_for_key(key: str) -> tuple[float, float]:
    """Liefert das DTMF-Frequenzpaar (Hz) für eine Taschenrechner-Taste."""
    return DTMF_FREQUENCIES.get(key, DEFAULT_FREQUENCIES)


def generate_dtmf_wav(
    low_freq: float,
    high_freq: float,
    duration_ms: int = 90,
    sample_rate: int = 22050,
    volume: float = 0.25,
) -> bytes:
    """Erzeugt einen zweifrequenten Telefon-Tastenton als PCM-WAV-Bytes im Speicher."""
    if duration_ms <= 0:
        raise ValueError("duration_ms muss größer als 0 sein.")
    if sample_rate <= 0:
        raise ValueError("sample_rate muss größer als 0 sein.")
    if not 0.0 <= volume <= 1.0:
        raise ValueError("volume muss zwischen 0.0 und 1.0 liegen.")

    num_samples = max(1, int(sample_rate * duration_ms / 1000))
    # Kurze Ein- und Ausblendrampe (5 ms) verhindert hörbares Knacken am Tonende.
    fade_samples = min(num_samples // 2, max(1, int(sample_rate * 0.005)))
    max_amplitude = 32767 * volume

    pcm_frames = bytearray()
    for i in range(num_samples):
        t = i / sample_rate
        mixed_wave = 0.5 * (
            math.sin(2.0 * math.pi * low_freq * t)
            + math.sin(2.0 * math.pi * high_freq * t)
        )

        envelope = 1.0
        if i < fade_samples:
            envelope = i / fade_samples
        elif i >= num_samples - fade_samples:
            envelope = (num_samples - 1 - i) / fade_samples

        sample = int(max(-32768, min(32767, round(mixed_wave * max_amplitude * envelope))))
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
    """Verwaltet zwischengespeicherte Telefon-Tastentöne und deren Wiedergabe."""

    def __init__(
        self,
        enabled: bool = True,
        duration_ms: int = 90,
        sample_rate: int = 22050,
        volume: float = 0.25,
        play_backend: Callable[[bytes], None] | None = None,
    ) -> None:
        self.enabled: bool = enabled
        self.duration_ms: int = duration_ms
        self.sample_rate: int = sample_rate
        self.volume: float = volume
        self._play_backend: Callable[[bytes], None] = (
            play_backend if play_backend is not None else _default_play_backend
        )
        # Alle Standard-Tastentöne vorab erzeugen, damit Klicks verzögerungsfrei bleiben
        # und asynchrone Wiedergabe stabile Puffer-Referenzen behält.
        self._wav_cache: dict[str, bytes] = {
            key: generate_dtmf_wav(
                low_freq,
                high_freq,
                duration_ms=self.duration_ms,
                sample_rate=self.sample_rate,
                volume=self.volume,
            )
            for key, (low_freq, high_freq) in DTMF_FREQUENCIES.items()
        }

    def get_wav_for_key(self, key: str) -> bytes:
        """Gibt die zwischengespeicherten WAV-Daten für eine Taste zurück."""
        if key not in self._wav_cache:
            low_freq, high_freq = get_frequencies_for_key(key)
            self._wav_cache[key] = generate_dtmf_wav(
                low_freq,
                high_freq,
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
