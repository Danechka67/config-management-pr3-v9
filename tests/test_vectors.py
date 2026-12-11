"""Проверка трёх поэлементных сдвигов через дамп памяти."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.__main__ import main

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
FIRST = 1024
EXPECTED = (
    (64, 24, 7, 1, 16, 4, 1, 1),
    (0, 0, 2, 1, 0, 1, 0, 0),
    (10, 10, 7, 7, 1, 7, 10, 1),
)


class VectorTests(unittest.TestCase):
    """Результаты сверяются по CSV для каждой из трёх программ."""

    def test_vectors(self):
        """Все восемь результатов записываются в исходные ячейки."""
        with TemporaryDirectory() as directory:
            binary = Path(directory) / "vector.bin"
            dump = Path(directory) / "vector.csv"
            for index, expected in enumerate(EXPECTED, start=1):
                with self.subTest(example=index):
                    self.check_example(index, expected, binary, dump)

    def check_example(self, index, expected, binary, dump):
        """Запустить CLI и проверить адреса и значения из дампа."""
        source = EXAMPLES / f"vector{index}.json"
        self.assertEqual(main(["assemble", str(source), str(binary)]), 0)
        addresses = f"{FIRST}:{FIRST + len(expected) - 1}"
        args = ["interpret", str(binary), str(dump), "--range", addresses]
        self.assertEqual(main(args), 0)
        with dump.open(encoding="utf-8", newline="") as stream:
            rows = [(int(row["address"]), int(row["value"]))
                    for row in csv.DictReader(stream)]
        self.assertEqual(rows, list(enumerate(expected, start=FIRST)))
