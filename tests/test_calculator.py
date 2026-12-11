"""Unit-Tests für calculator.py."""

import unittest
from calculator import add, subtract, multiply, divide, calculate


class TestCalculator(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add(-1, 1), 0)

    def test_subtract(self):
        self.assertEqual(subtract(10, 4), 6)
        self.assertEqual(subtract(0, 5), -5)

    def test_multiply(self):
        self.assertEqual(multiply(3, 7), 21)
        self.assertEqual(multiply(5, 0), 0)

    def test_divide(self):
        self.assertEqual(divide(8, 2), 4)
        self.assertAlmostEqual(divide(7, 2), 3.5)

    def test_divide_by_zero(self):
        with self.assertRaises(ValueError):
            divide(10, 0)

    def test_calculate_dispatch(self):
        self.assertEqual(calculate(6, "+", 4), 10)
        self.assertEqual(calculate(6, "-", 4), 2)
        self.assertEqual(calculate(6, "*", 4), 24)
        self.assertEqual(calculate(6, "/", 4), 1.5)

    def test_calculate_invalid_operator(self):
        with self.assertRaises(ValueError):
            calculate(2, "^", 3)


if __name__ == "__main__":
    unittest.main()
