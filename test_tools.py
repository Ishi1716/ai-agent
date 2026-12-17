
from tools import calculator, get_current_time


def test_calculator_multiplication():
    assert calculator("125 * 48") == 6000


def test_calculator_addition():
    assert calculator("245 + 350") == 595


def test_calculator_combined_expression():
    assert calculator("245 * 18 + 350") == 4760


def test_calculator_invalid_expression():
    result = calculator("hello")
    assert isinstance(result, str)


def test_get_current_time():
    result = get_current_time()
    assert isinstance(result, str)
    assert len(result) > 0
