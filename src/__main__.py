"""Консольный интерфейс конвертера."""

import argparse
from pathlib import Path

from .converter import ConfigError, convert


def main() -> None:
    """Прочитать учебный конфиг и записать проверенный TOML."""
    parser = argparse.ArgumentParser(
        description="Преобразование учебного конфига варианта 15 в TOML."
    )
    parser.add_argument("-i", "--input", required=True, type=Path,
                        help="входной файл в кодировке UTF-8")
    parser.add_argument("-o", "--output", required=True, type=Path,
                        help="выходной файл TOML")
    args = parser.parse_args()

    try:
        if args.input.resolve() == args.output.resolve():
            raise ConfigError("пути входного и выходного файлов совпадают")
        source = args.input.read_text(encoding="utf-8-sig")
        result = convert(source)
        args.output.write_text(result, encoding="utf-8")
    except (ConfigError, OSError, UnicodeError) as exc:
        parser.exit(1, f"Ошибка: {exc}\n")


if __name__ == "__main__":
    main()
