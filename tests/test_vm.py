"""Интеграционные проверки интерпретатора и единой памяти."""

from pathlib import Path
import tempfile
import unittest

from src.__main__ import main
from src.assembler import parse_program
from src.machine_code import encode
from src.vm import Machine

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def machine_for(source):
    """Собрать исходную программу и загрузить её в УВМ."""
    return Machine(b"".join(map(encode, parse_program(source))))


class MachineTests(unittest.TestCase):
    """Проверки памяти и команд."""

    def test_copy_and_dump(self):
        """Скопированный массив выгружается в CSV через CLI."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "copy.bin"
            dump = Path(directory) / "copy.csv"
            source = EXAMPLES / "copy.json"
            self.assertEqual(main(["assemble", str(source), str(binary)]), 0)
            args = ["interpret", str(binary), str(dump),
                    "--range", "1100:1102"]
            self.assertEqual(main(args), 0)
            self.assertEqual(dump.read_text(encoding="utf-8"),
                             "address,value\n1100,21\n1101,34\n1102,55\n")

    def test_code_and_data_share_memory(self):
        """Команда может читать байт программы как значение ячейки."""
        vm = machine_for('[{"op":"store","dest":1024,"source":0}]')
        vm.run()
        self.assertEqual(vm.read(1024), 53)

    def test_invalid_fetch(self):
        """Отклоняются неизвестная, неполная и испорченная инструкции."""
        for code in (bytes([0]), bytes([44]), bytes.fromhex("2c 00 00 00 80")):
            with self.subTest(code=code):
                with self.assertRaises(ValueError):
                    Machine(code).run()

    def test_indirect_address_out_of_range(self):
        """Сумма указателя и смещения проверяется перед чтением."""
        vm = machine_for('[{"op":"read","base":100,"dest":200,"offset":1}]')
        vm.write(131071, 100)
        with self.assertRaisesRegex(ValueError, "вне памяти"):
            vm.run()

    def test_shift_program(self):
        """ASR читает оба косвенных операнда, включая смещение."""
        vm = machine_for((EXAMPLES / "shift.json").read_text(encoding="utf-8"))
        vm.run()
        self.assertEqual(vm.read(1100), 11)

    def test_signed_shift_and_invalid_count(self):
        """Сдвиг сохраняет знак и отклоняет отрицательный счётчик."""
        source = '[{"op":"asr","offset":1,"dest":1100,"left":100,"right":101}]'
        for count, expected in ((0, -93), (3, -12), (100, -1), (-1, None)):
            with self.subTest(count=count):
                vm = machine_for(source)
                vm.write(1024, 100)
                vm.write(1032, 101)
                vm.write(-93, 1024)
                vm.write(count, 1033)
                if expected is None:
                    with self.assertRaisesRegex(ValueError, "сдвиг"):
                        vm.run()
                else:
                    vm.run()
                    self.assertEqual(vm.read(1100), expected)
