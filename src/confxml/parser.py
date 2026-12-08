"""Разбор учебного конфигурационного языка (вариант 2) с помощью lark.

Результат трансляции -- список значений верхнего уровня: целые числа
(int) и массивы (list). Константы вычисляются на этапе трансляции.
"""

from lark import Lark, Transformer, UnexpectedCharacters
from lark import UnexpectedInput, v_args
from lark.exceptions import VisitError

from confxml.errors import ConfigError

GRAMMAR = r"""
start: statement*
?statement: definition | value
definition: "(" "def" NAME value ")" ";"
?value: NUMBER | array | reference
array: "'(" value* ")"
reference: "?{" NAME "}"

NUMBER: /[1-9][0-9]*/
NAME: /[_a-z]+/
COMMENT: /REM(?!\S)[^\n]*/

%import common.WS
%ignore WS
%ignore COMMENT
"""

PARSER = Lark(GRAMMAR, parser="lalr", start="start")


@v_args(inline=True)
class Evaluator(Transformer):
    """Вычисляет дерево разбора, подставляя значения констант.

    Узлы обходятся снизу вверх и слева направо, поэтому определение
    константы выполняется раньше всех последующих ссылок на неё.
    """

    def __init__(self):
        """Создаёт пустую таблицу констант."""
        super().__init__()
        self.constants = {}

    def NUMBER(self, token):
        """Преобразует токен числа в int."""
        return int(token)

    def array(self, *items):
        """Собирает массив из вычисленных элементов."""
        return list(items)

    def definition(self, name, value):
        """Запоминает константу; в вывод определение не попадает."""
        if name in self.constants:
            raise ConfigError(
                f"line {name.line}: constant '{name}' is already defined"
            )
        self.constants[str(name)] = value

    def reference(self, name):
        """Возвращает значение ранее объявленной константы."""
        if name not in self.constants:
            raise ConfigError(
                f"line {name.line}: constant '{name}' is not defined"
            )
        return self.constants[str(name)]

    def start(self, *items):
        """Возвращает значения верхнего уровня без определений."""
        return [item for item in items if item is not None]


def describe_error(exc):
    """Формирует понятное сообщение о синтаксической ошибке."""
    if isinstance(exc, UnexpectedCharacters):
        found = f"character {exc.char!r}"
    else:
        found = repr(exc.token.value) if exc.token.value else "end of input"
    return f"Syntax error at line {exc.line}, column {exc.column}: {found}"


def translate(text):
    """Разбирает текст и возвращает список значений верхнего уровня.

    Raises:
        ConfigError: при синтаксической или семантической ошибке.
    """
    try:
        tree = PARSER.parse(text)
    except UnexpectedInput as exc:
        raise ConfigError(describe_error(exc)) from exc
    try:
        return Evaluator().transform(tree)
    except VisitError as exc:
        raise exc.orig_exc from None