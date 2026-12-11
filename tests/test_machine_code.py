"""Проверки кодирования по контрольным примерам из спецификации."""

from pathlib import Path
import tempfile
import unittest

from src.__main__ import main
from src.assembler import parse_program
from src.machine_code import encode

SPEC = Path(__file__).resolve().parents[1] / "examples" / "spec.json"
EXPECTED = tuple(map(bytes.fromhex, (
    "2C 2E CC 02 00",
    "E6 35 80 6B 01 FF 02",
    "F5 65 80 CA 00",
    "8B 17 20 01 00 61 80 BE 00",
)))


class MachineCodeTests(unittest.TestCase):
    """Проверки байтов четырёх инструкций и записи файла через CLI."""

    def test_instruction_bytes(self):
        """Матчи полей подтверждаются независимыми байтами из задания."""
        program = parse_program(SPEC.read_text(encoding="utf-8"))
        self.assertEqual(tuple(map(encode, program)), EXPECTED)

    def test_cli_writes_binary(self):
        """CLI сохраняет все четыре инструкции в исходном порядке."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "spec.bin"
            self.assertEqual(main(["assemble", str(SPEC), str(output)]), 0)
            self.assertEqual(output.read_bytes(), b"".join(EXPECTED))
