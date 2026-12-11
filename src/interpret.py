"""Выполнение бинарной программы и выгрузка диапазона памяти."""

import csv
import re

from src.vm import LAST_ADDRESS, MEMORY_SIZE, Machine

ADDRESS_RANGE = re.compile(r"([0-9]{1,6}):([0-9]{1,6})")


def parse_range(text):
    """Проверить включительный диапазон START:END."""
    match = ADDRESS_RANGE.fullmatch(text)
    if not match:
        raise ValueError("диапазон должен иметь формат НАЧАЛО:КОНЕЦ")
    start, end = map(int, match.groups())
    if not start <= end <= LAST_ADDRESS:
        limit = f"0 <= начало <= конец <= {LAST_ADDRESS}"
        raise ValueError(f"нужен диапазон {limit}")
    return start, end


def write_dump(path, machine, start, end):
    """Записать адрес и значение каждой ячейки диапазона в CSV."""
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("address", "value"))
        writer.writerows((address, machine.read(address))
                         for address in range(start, end + 1))


def interpret(options):
    """Выполнить программу, а затем записать дамп."""
    start, end = parse_range(options.addresses)
    with options.program.open("rb") as stream:
        code = stream.read(MEMORY_SIZE + 1)
    machine = Machine(code)
    machine.run()
    write_dump(options.dump, machine, start, end)
    print(f"Дамп записан: {options.dump} ({start}–{end})")
