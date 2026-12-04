from solution import fizzbuzz


def test_multiples():
    assert fizzbuzz(15) == "FizzBuzz"
    assert fizzbuzz(3) == "Fizz"
    assert fizzbuzz(5) == "Buzz"


def test_plain():
    assert fizzbuzz(7) == "7"
    assert fizzbuzz(1) == "1"
