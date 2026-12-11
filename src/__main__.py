"""Интерфейс командной строки УВМ."""

import argparse
from pathlib import Path
import sys

from src.assembler import parse_program
from src.interpret import interpret
from src.machine_code import encode

ERROR = 1
SUCCESS = 0


def parser():
    """Описать параметры ассемблера."""
    root = argparse.ArgumentParser(description="Учебная ВМ, вариант 9")
    commands = root.add_subparsers(dest="command", required=True)
    asm = commands.add_parser("assemble", help="ассемблировать программу")
    asm.add_argument("source", type=Path, help="входной JSON")
    asm.add_argument("output", type=Path, help="выходной бинарный файл")
    asm.add_argument("--test", action="store_true", help="показать байты")
    asm.set_defaults(handler=assemble)
    run = commands.add_parser("interpret", help="выполнить программу")
    run.add_argument("program", type=Path, help="входной бинарный файл")
    run.add_argument("dump", type=Path, help="выходной CSV")
    run.add_argument("--range", dest="addresses", required=True,
                     help="включительный диапазон START:END")
    run.set_defaults(handler=interpret)
    return root


def assemble(options):
    """Записать машинный код и показать размер и тестовые байты."""
    program = parse_program(options.source.read_text(encoding="utf-8"))
    chunks = [encode(instruction) for instruction in program]
    code = b"".join(chunks)
    options.output.write_bytes(code)
    print(f"Размер двоичного файла: {len(code)} байт")
    if options.test:
        for chunk in chunks:
            print(", ".join(f"0x{byte:02X}" for byte in chunk))


def main(argv=None):
    """Обработать CLI и сообщить об ошибках программы или файлов."""
    options = parser().parse_args(argv)
    try:
        options.handler(options)
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return ERROR
    return SUCCESS


if __name__ == "__main__":
    raise SystemExit(main())
