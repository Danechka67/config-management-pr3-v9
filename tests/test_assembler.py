"""Проверки промежуточного представления и ошибок JSON."""

from pathlib import Path
import unittest

from src.assembler import parse_program

SPEC = Path(__file__).resolve().parents[1] / "examples" / "spec.json"


class AssemblerTests(unittest.TestCase):
    """Проверки контракта ассемблера."""

    def test_spec_fields(self):
        """Все поля совпадают с четырьмя примерами в задании."""
        program = parse_program(SPEC.read_text(encoding="utf-8"))
        self.assertEqual([item.fields() for item in program], [
            {"A": 44, "B": 184, "C": 358},
            {"A": 38, "B": 215, "C": 727, "D": 767},
            {"A": 53, "B": 407, "C": 405},
            {"A": 11, "B": 94, "C": 9, "D": 388, "E": 381},
        ])

    def test_invalid_operands(self):
        """Неверные команды и поля отклоняются с номером команды."""
        for record in (
            '{"op":"halt"}',
            '{"op":"load","value":-1,"dest":1}',
            '{"op":"load","value":2048,"dest":1}',
            '{"op":"load","value":true,"dest":1}',
            '{"op":"load","value":1,"dest":131072}',
            '{"op":"load","dest":1}',
            '{"op":"load","value":1,"dest":1,"extra":2}',
        ):
            with self.subTest(record=record):
                with self.assertRaisesRegex(ValueError, "команда 1"):
                    parse_program(f"[{record}]")

    def test_invalid_document(self):
        """Дубликаты полей, неверный JSON и неверный корень отклоняются."""
        for source in ('[{"op":"load","op":"read"}]', '[', '{}'):
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    parse_program(source)
