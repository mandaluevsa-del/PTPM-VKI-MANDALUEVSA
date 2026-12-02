import unittest
from converter import Converter


class TestConverter(unittest.TestCase):
    def test_ge_100dot7_returns_1000(self):
        self.assertEqual(Converter.do(100.7), 1000)
        self.assertEqual(Converter.do(150.5), 1000)
        self.assertEqual(Converter.do(10**12), 1000)

    def test_positive_between_0_and_100dot7_returns_int_part(self):
        self.assertEqual(Converter.do(65.7), 65)
        self.assertEqual(Converter.do(99.9), 99)
        self.assertEqual(Converter.do(0.1), 0)

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.do(0.0)

    def test_negative_between_minus30_4_and_0_returns_int_part_minus_5(self):
        self.assertEqual(Converter.do(-30.4), int(-30.4) - 5)
        self.assertEqual(Converter.do(-1.2), int(-1.2) - 5)
        self.assertEqual(Converter.do(-0.1), int(-0.1) - 5)

    def test_le_minus30_5_returns_minus2000(self):
        self.assertEqual(Converter.do(-30.5), -2000)
        self.assertEqual(Converter.do(-94.5), -2000)
        self.assertEqual(Converter.do(-10**12), -2000)


if __name__ == "__main__":
    unittest.main()
