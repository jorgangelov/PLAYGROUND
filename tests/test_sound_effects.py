"""Unit-Tests für sound_effects.py."""

import io
import struct
import unittest
import wave

from sound_effects import (
    CARTOON_SOUNDS,
    DEFAULT_CARTOON_SOUND,
    CartoonSoundSpec,
    SoundPlayer,
    generate_cartoon_wav,
    get_sound_spec_for_key,
)


class TestSoundEffects(unittest.TestCase):
    def test_cartoon_specs_for_keys_and_fallback(self) -> None:
        self.assertEqual(get_sound_spec_for_key("1"), CARTOON_SOUNDS["1"])
        self.assertEqual(get_sound_spec_for_key("="), CARTOON_SOUNDS["="])
        self.assertEqual(get_sound_spec_for_key("*"), CARTOON_SOUNDS["*"])
        self.assertEqual(get_sound_spec_for_key("unknown"), DEFAULT_CARTOON_SOUND)

    def test_all_calculator_keys_have_unique_cartoon_sounds(self) -> None:
        expected_keys = {
            "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
            ".", "+", "-", "*", "/", "=", "C", "⌫",
        }
        self.assertTrue(expected_keys.issubset(CARTOON_SOUNDS.keys()))
        self.assertEqual(len(set(CARTOON_SOUNDS.values())), len(CARTOON_SOUNDS))

    def test_generate_cartoon_wav_format_and_waveforms(self) -> None:
        for waveform in ("sine", "triangle", "square", "wobble"):
            spec = CartoonSoundSpec(
                start_freq=300.0,
                end_freq=900.0,
                duration_ms=80,
                waveform=waveform,
                vibrato_hz=20.0,
                vibrato_depth=0.1,
            )
            wav_bytes = generate_cartoon_wav(spec, sample_rate=16000, volume=0.3)
            self.assertTrue(wav_bytes.startswith(b"RIFF"))

            with wave.open(io.BytesIO(wav_bytes), "rb") as wav_file:
                self.assertEqual(wav_file.getnchannels(), 1)
                self.assertEqual(wav_file.getsampwidth(), 2)
                self.assertEqual(wav_file.getframerate(), 16000)
                self.assertEqual(wav_file.getnframes(), 1280)
                frames = wav_file.readframes(1280)

            samples = struct.unpack("<1280h", frames)
            self.assertGreater(max(samples), 0)
            self.assertLess(min(samples), 0)

    def test_generate_cartoon_wav_validation(self) -> None:
        valid_spec = CartoonSoundSpec(300.0, 900.0, duration_ms=80, waveform="sine")
        with self.assertRaises(ValueError):
            generate_cartoon_wav(valid_spec, duration_ms=0)
        with self.assertRaises(ValueError):
            generate_cartoon_wav(valid_spec, sample_rate=-1)
        with self.assertRaises(ValueError):
            generate_cartoon_wav(valid_spec, volume=1.5)
        with self.assertRaises(ValueError):
            generate_cartoon_wav(CartoonSoundSpec(0.0, 900.0))
        with self.assertRaises(ValueError):
            generate_cartoon_wav(CartoonSoundSpec(300.0, 900.0, waveform="invalid"))

    def test_sound_player_plays_and_caches_wav(self) -> None:
        played: list[bytes] = []
        player = SoundPlayer(play_backend=played.append)

        self.assertTrue(player.play_key("5"))
        self.assertTrue(player.play_key("5"))
        self.assertEqual(len(played), 2)
        self.assertIs(played[0], played[1])

        self.assertTrue(player.play_key("custom"))
        self.assertEqual(len(played), 3)

    def test_sound_player_toggle_and_error_handling(self) -> None:
        played: list[bytes] = []
        player = SoundPlayer(enabled=True, play_backend=played.append)

        self.assertFalse(player.toggle())
        self.assertFalse(player.play_key("1"))
        self.assertEqual(len(played), 0)

        player.set_enabled(True)
        self.assertTrue(player.play_key("1"))
        self.assertEqual(len(played), 1)

        def failing_backend(_: bytes) -> None:
            raise RuntimeError("Kein Audiogerät")

        failing_player = SoundPlayer(play_backend=failing_backend)
        self.assertFalse(failing_player.play_key("2"))


if __name__ == "__main__":
    unittest.main()
