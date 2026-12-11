"""Unit-Tests für die GUI-Logik in calculator_gui.py."""

import unittest
from calculator_gui import CalculatorEngine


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


if __name__ == "__main__":
    unittest.main()
