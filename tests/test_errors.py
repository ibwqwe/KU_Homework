"""Тесты выявления синтаксических и семантических ошибок."""

import pytest

from confxml.errors import ConfigError
from confxml.parser import translate

SYNTAX_ERRORS = [
    "0",
    "01",
    "-5",
    "+5",
    "1.5",
    "(1 2)",
    "'(1 2",
    "'(1 2))",
    "(def x 1)",
    "(def x);",
    "(def X 1);",
    "(def x1 1);",
    "(def x 1 2);",
    "(define x 1);",
    "?{x",
    "?{}",
    "?{X}",
    "?x",
    "rem comment\n1",
    "REMARK",
    "x",
    "'(1, 2)",
    "@",
]


@pytest.mark.parametrize("text", SYNTAX_ERRORS)
def test_syntax_errors(text):
    """Некорректный текст приводит к ConfigError с позицией."""
    with pytest.raises(ConfigError, match="Syntax error"):
        translate(text)


def test_error_position():
    """Сообщение содержит строку и столбец ошибки."""
    with pytest.raises(ConfigError, match="line 2, column 3"):
        translate("1\n2 @")


def test_error_end_of_input():
    """Обрыв текста сообщается как конец ввода."""
    with pytest.raises(ConfigError, match="end of input"):
        translate("'(1 2")


def test_undefined_constant():
    """Ссылка на необъявленную константу."""
    with pytest.raises(ConfigError, match="'x' is not defined"):
        translate("?{x}")


def test_use_before_definition():
    """Константу нельзя использовать до объявления."""
    with pytest.raises(ConfigError, match="line 1.*not defined"):
        translate("?{x} (def x 1);")


def test_undefined_inside_nested_array():
    """Необъявленная константа в глубине вложенности."""
    with pytest.raises(ConfigError, match="'y' is not defined"):
        translate("'( '( 1 ?{y} ) )")


def test_redefinition():
    """Повторное объявление константы запрещено."""
    with pytest.raises(ConfigError, match="line 2.*already defined"):
        translate("(def x 1);\n(def x 2);")