"""Тесты разбора и вычисления: все конструкции языка и их вложенность."""

import pytest

from confxml.parser import translate


@pytest.mark.parametrize("text, expected", [
    ("", []),
    ("7", [7]),
    ("1234567890", [1234567890]),
    ("1 2 3", [1, 2, 3]),
])
def test_numbers(text, expected):
    """Числа: [1-9][0-9]*."""
    assert translate(text) == expected


@pytest.mark.parametrize("text, expected", [
    ("'()", [[]]),
    ("'( )", [[]]),
    ("'(1 2 3)", [[1, 2, 3]]),
    ("'(  1   22\n333 )", [[1, 22, 333]]),
    ("'( '(1 2) '() '( '(3) ) )", [[[1, 2], [], [[3]]]]),
])
def test_arrays(text, expected):
    """Массивы: пустые, обычные и вложенные."""
    assert translate(text) == expected


@pytest.mark.parametrize("text", [
    "REM только комментарий",
    "REM\n",
    "REM комментарий\n5\nREM ещё один",
    "'( 1 REM внутри массива\n 2 )",
    "(def x 1); REM после определения\n?{x}",
])
def test_comments_ignored(text):
    """Однострочные комментарии REM игнорируются везде."""
    assert translate(text) in ([], [5], [[1, 2]], [1])


def test_comment_text_is_not_parsed():
    """Содержимое комментария не влияет на результат."""
    assert translate("REM (def ?{ '( !!!\n42") == [42]


def test_definition_outputs_nothing():
    """Определение константы не попадает в результат."""
    assert translate("(def a 5);") == []


def test_constant_number():
    """Вычисление константы-числа: ?{имя}."""
    assert translate("(def port 80);\n?{port}") == [80]


def test_constant_array():
    """Вычисление константы-массива."""
    assert translate("(def p '(1 2));?{p}") == [[1, 2]]


def test_reference_inside_array():
    """Ссылка на константу внутри массива."""
    text = "(def a 1);(def b '(2 3));'( ?{a} ?{b} ?{a} )"
    assert translate(text) == [[1, [2, 3], 1]]


def test_definition_uses_earlier_constant():
    """Значение определения может быть ссылкой на другую константу."""
    text = "(def a '(1));(def b '( ?{a} ?{a} ));?{b}"
    assert translate(text) == [[[1], [1]]]


def test_name_charset():
    """Имена состоят из [_a-z]+, включая служебные слова."""
    text = "(def _a_b_ 1);(def define 2);(def def_ 3);?{_a_b_}?{define}"
    assert translate(text) == [1, 2]


def test_whitespace_flexibility():
    """Пробелы и переводы строк между токенами не важны."""
    text = "( def\n x\n 5 )\n;\n?{ x }"
    assert translate(text) == [5]


def test_mixed_top_level_order():
    """Значения верхнего уровня выводятся в порядке записи."""
    text = "5 (def a 6); '(1) ?{a} 7"
    assert translate(text) == [5, [1], 6, 7]