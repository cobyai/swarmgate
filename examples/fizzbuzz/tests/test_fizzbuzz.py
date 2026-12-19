import unittest

from solution import fizzbuzz


class TestFizzBuzz(unittest.TestCase):
    def test_multiples(self):
        self.assertEqual(fizzbuzz(15), "FizzBuzz")
        self.assertEqual(fizzbuzz(3), "Fizz")
        self.assertEqual(fizzbuzz(5), "Buzz")

    def test_plain(self):
        self.assertEqual(fizzbuzz(7), "7")
        self.assertEqual(fizzbuzz(1), "1")


if __name__ == "__main__":
    unittest.main()
