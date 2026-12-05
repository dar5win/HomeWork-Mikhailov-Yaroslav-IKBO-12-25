"""Проверки грамматики, трансляции, примеров и интерфейса CLI."""

import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from src.converter import ConfigError, convert


ROOT = Path(__file__).resolve().parents[1]


class ConverterTests(unittest.TestCase):
    """Проверки транслятора."""

    def test_numbers(self):
        self.assertEqual(
            tomllib.loads(convert("0001. 0.25 9.75 ٢.٥"))["values"],
            [1.0, 0.25, 9.75, 2.5],
        )

    def test_arrays(self):
        self.assertEqual(
            tomllib.loads(convert("(list (list 2.) (list) 3.)"))["values"],
            [[[2.0], [], 3.0]],
        )

    def test_comments(self):
        source = "|| начало\n(list 1. || внутри\n2.) || конец"
        self.assertEqual(tomllib.loads(convert(source))["values"],
                         [[1.0, 2.0]])

    def test_constants_and_nested_references(self):
        source = (
            "set count = 2.\n"
            "set items = (list #[count] 3.5)\n"
            "set alias = #[items]\n"
            "(list #[alias] #[count])"
        )
        self.assertEqual(tomllib.loads(convert(source))["values"],
                         [[[2.0, 3.5], 2.0]])

    def test_empty_result(self):
        for source in ("", "|| комментарий", "set total = 1."):
            with self.subTest(source=source):
                self.assertEqual(convert(source), "values = []\n")

    def test_syntax_errors(self):
        invalid = ("1", "-1.", ".5", "1.e2", "1.2.", "(list 1.2.)",
                   "(list 1., 2.)",
                   "(list 1.", "set X = 2.", "setbad = 1.", "#[x")
        for source in invalid:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "синтаксическая"):
                    convert(source)

    def test_error_position(self):
        with self.assertRaisesRegex(ConfigError, "строка 2, столбец 2"):
            convert("1.\n(")

    def test_semantic_errors(self):
        for source in ("#[x]", "#[x]\nset x = 1.", "set x = #[x]"):
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "не объявлена"):
                    convert(source)
        with self.assertRaisesRegex(ConfigError, "уже объявлена"):
            convert("set x = 1.\nset x = 2.")
        with self.assertRaisesRegex(ConfigError, "вне диапазона"):
            convert("9" * 400 + ".")

    def test_examples(self):
        examples = {
            "weather": [[25.0, [21.5, 22.3, 24.7]]],
            "production": [[0.5, [0.49, 0.50], [0.51, 0.50]]],
            "graphics": [1.25, [[0.10, 0.15, 0.20], [0.95, 0.95, 0.95]]],
        }
        for name, expected in examples.items():
            with self.subTest(name=name):
                path = ROOT / "examples" / f"{name}.cfg"
                result = convert(path.read_text(encoding="utf-8"))
                self.assertEqual(tomllib.loads(result)["values"], expected)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.cfg"
            output = Path(directory) / "output.toml"
            command = [sys.executable, "-m", "src", "--input", str(source),
                       "--output", str(output)]
            source.write_text("1.", encoding="utf-8")
            result = subprocess.run(command, cwd=ROOT, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_text(encoding="utf-8"),
                             "values = [1.0]\n")
            source.write_text("1", encoding="utf-8")
            result = subprocess.run(command, cwd=ROOT, capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stderr)
            self.assertEqual(output.read_text(encoding="utf-8"),
                             "values = [1.0]\n")
