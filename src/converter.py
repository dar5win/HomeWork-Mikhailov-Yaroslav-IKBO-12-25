"""Разбор входного языка и подготовка документа TOML."""

from math import isfinite
from pathlib import Path
from unicodedata import decimal

from lark import Lark, Token, Transformer_NonRecursive, UnexpectedInput, v_args
from lark.exceptions import VisitError


GRAMMAR = Path(__file__).with_name("grammar.lark")
PARSER = Lark.open(str(GRAMMAR), parser="lalr")


class ConfigError(ValueError):
    """Ошибка в конфигурации с координатами фрагмента."""


def error_at(token: Token, message: str) -> ConfigError:
    """Добавить номер строки и столбца к сообщению."""
    location = f"строка {token.line}, столбец {token.column}"
    return ConfigError(f"{location}: {message}")


@v_args(inline=True)
class Evaluate(Transformer_NonRecursive):
    """Вычислить константы в порядке появления объявлений."""

    def __init__(self):
        """Создать пустую таблицу констант."""
        super().__init__()
        self.constants = {}

    def start(self, *items):
        """Оставить значения верхнего уровня и убрать объявления."""
        return [item for item in items if item is not None]

    def declaration(self, name, value):
        """Запомнить значение новой константы."""
        if name in self.constants:
            raise error_at(name, f"константа «{name}» уже объявлена")
        self.constants[name] = value

    def reference(self, name):
        """Подставить ранее объявленное значение."""
        try:
            return self.constants[name]
        except KeyError:
            raise error_at(name, f"константа «{name}» не объявлена") from None

    def number(self, token):
        """Преобразовать написание числа в допустимый литерал TOML."""
        digits = "".join("." if ch == "." else str(decimal(ch)) for ch in token)
        whole, fraction = digits.split(".")
        literal = f"{whole.lstrip('0') or '0'}.{fraction or '0'}"
        if not isfinite(float(literal)):
            raise error_at(token, "число вне диапазона TOML float")
        return literal

    def array(self, *items):
        """Сформировать литерал массива TOML из вычисленных элементов."""
        return "[" + ", ".join(items) + "]"


def convert(source: str) -> str:
    """Преобразовать исходный текст в TOML с ключом values."""
    try:
        tree = PARSER.parse(source)
        values = Evaluate().transform(tree)
    except UnexpectedInput as exc:
        position = getattr(exc, "pos_in_stream", len(source))
        if getattr(getattr(exc, "token", None), "type", None) == "$END":
            position = len(source)
        line = source.count("\n", 0, position) + 1
        column = position - source.rfind("\n", 0, position)
        raise ConfigError(
            f"строка {line}, столбец {column}: синтаксическая ошибка"
        ) from None
    except VisitError as exc:
        raise exc.orig_exc from None

    return "values = [" + ", ".join(values) + "]\n"
