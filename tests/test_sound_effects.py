"""Unit-Tests für sound_effects.py."""

import io
import struct
import unittest
import wave

from sound_effects import (
    DEFAULT_FREQUENCIES,
    DTMF_FREQUENCIES,
    SoundPlayer,
    generate_dtmf_wav,
    get_frequencies_for_key,
)


class TestSoundEffects(unittest.TestCase):
    def test_dtmf_frequencies_for_digits_and_operators(self) -> None:
        self.assertEqual(get_frequencies_for_key("1"), (697.0, 1209.0))
        self.assertEqual(get_frequencies_for_key("5"), (770.0, 1336.0))
        self.assertEqual(get_frequencies_for_key("9"), (852.0, 1477.0))
        self.assertEqual(get_frequencies_for_key("0"), (941.0, 1336.0))
        self.assertEqual(get_frequencies_for_key("*"), (941.0, 1209.0))
        self.assertEqual(get_frequencies_for_key("unknown"), DEFAULT_FREQUENCIES)

    def test_all_calculator_keys_have_unique_tone_pairs(self) -> None:
        expected_keys = {
            "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
            ".", "+", "-", "*", "/", "=", "C", "⌫",
        }
        self.assertTrue(expected_keys.issubset(DTMF_FREQUENCIES.keys()))
        self.assertEqual(len(set(DTMF_FREQUENCIES.values())), len(DTMF_FREQUENCIES))

    def test_generate_dtmf_wav_format_and_signal(self) -> None:
        wav_bytes = generate_dtmf_wav(697.0, 1209.0, duration_ms=80, sample_rate=16000, volume=0.3)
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

    def test_generate_dtmf_wav_validation(self) -> None:
        with self.assertRaises(ValueError):
            generate_dtmf_wav(697.0, 1209.0, duration_ms=0)
        with self.assertRaises(ValueError):
            generate_dtmf_wav(697.0, 1209.0, sample_rate=-1)
        with self.assertRaises(ValueError):
            generate_dtmf_wav(697.0, 1209.0, volume=1.5)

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
