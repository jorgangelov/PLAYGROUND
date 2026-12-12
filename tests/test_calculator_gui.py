"""Unit-Tests für die GUI-Logik in calculator_gui.py."""

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import calculator_gui
from calculator_gui import CalculatorApp, CalculatorEngine


class TestCalculatorEngine(unittest.TestCase):
    def setUp(self):
        self.engine = CalculatorEngine()

    def test_basic_addition(self):
        self.engine.press_digit("1")
        self.engine.press_digit("2")
        self.engine.press_operator("+")
        self.engine.press_digit("8")
        self.assertEqual(self.engine.press_equals(), "20")

    def test_decimal_and_multiplication(self):
        self.engine.press_digit("2")
        self.engine.press_decimal()
        self.engine.press_digit("5")
        self.engine.press_operator("*")
        self.engine.press_digit("4")
        self.assertEqual(self.engine.press_equals(), "10")

    def test_chained_operations(self):
        self.engine.press_digit("1")
        self.engine.press_digit("0")
        self.engine.press_operator("-")
        self.engine.press_digit("3")
        self.engine.press_operator("+")
        self.assertEqual(self.engine.display, "7")
        self.engine.press_digit("5")
        self.assertEqual(self.engine.press_equals(), "12")

    def test_division_by_zero_and_recovery(self):
        self.engine.press_digit("9")
        self.engine.press_operator("/")
        self.engine.press_digit("0")
        self.assertEqual(self.engine.press_equals(), "Fehler")
        self.assertEqual(self.engine.press_digit("4"), "4")

    def test_backspace_and_clear(self):
        self.engine.press_digit("5")
        self.engine.press_digit("6")
        self.assertEqual(self.engine.press_backspace(), "5")
        self.assertEqual(self.engine.press_backspace(), "0")
        self.engine.press_digit("9")
        self.assertEqual(self.engine.clear(), "0")


class TestCalculatorAppSoundIntegration(unittest.TestCase):
    def _create_headless_app(self):
        played_keys: list[str] = []

        class FakeSoundPlayer:
            def play_key(self, key: str) -> bool:
                played_keys.append(key)
                return True

        class FakeStringVar:
            def __init__(self, value: str = "") -> None:
                self._value = value

            def set(self, value: str) -> None:
                self._value = value

            def get(self) -> str:
                return self._value

        fake_tk = SimpleNamespace(
            StringVar=FakeStringVar,
            Label=MagicMock(return_value=MagicMock()),
            Button=MagicMock(return_value=MagicMock()),
        )
        fake_root = MagicMock()

        with patch.object(calculator_gui, "tk", fake_tk):
            app = CalculatorApp(fake_root, sound_player=FakeSoundPlayer())
        return app, played_keys

    def test_button_handlers_trigger_sound_for_every_click(self) -> None:
        app, played_keys = self._create_headless_app()

        app._on_digit("7")
        app._on_decimal()
        app._on_digit("5")
        app._on_op("+")
        app._on_digit("2")
        app._on_equals()
        app._on_backspace()
        app._on_clear()

        self.assertEqual(played_keys, ["7", ".", "5", "+", "2", "=", "⌫", "C"])

    def test_keyboard_events_trigger_sound(self) -> None:
        app, played_keys = self._create_headless_app()

        events = [
            SimpleNamespace(char="3", keysym="3"),
            SimpleNamespace(char=",", keysym="comma"),
            SimpleNamespace(char="4", keysym="4"),
            SimpleNamespace(char="*", keysym="asterisk"),
            SimpleNamespace(char="2", keysym="2"),
            SimpleNamespace(char="\r", keysym="Return"),
            SimpleNamespace(char="\x08", keysym="BackSpace"),
            SimpleNamespace(char="\x1b", keysym="Escape"),
        ]
        for event in events:
            app._on_key(event)

        self.assertEqual(played_keys, ["3", ".", "4", "*", "2", "=", "⌫", "C"])
        self.assertEqual(app.display_var.get(), "0")


if __name__ == "__main__":
    unittest.main()
