"""Интерфейс командной строки УВМ."""

import argparse
from pathlib import Path
import sys

from src.assembler import parse_program

ERROR = 1
SUCCESS = 0


def parser():
    """Описать параметры ассемблера."""
    root = argparse.ArgumentParser(description="Учебная ВМ, вариант 9")
    commands = root.add_subparsers(dest="command", required=True)
    asm = commands.add_parser("assemble", help="ассемблировать программу")
    asm.add_argument("source", type=Path, help="входной JSON")
    asm.add_argument("output", type=Path, help="выходной бинарный файл")
    asm.add_argument("--test", action="store_true", help="показать поля")
    asm.set_defaults(handler=assemble)
    return root


def assemble(options):
    """Разобрать JSON и в тестовом режиме напечатать поля."""
    program = parse_program(options.source.read_text(encoding="utf-8"))
    if options.test:
        for instruction in program:
            print(", ".join(f"{key}={value}"
                            for key, value in instruction.fields().items()))
    else:
        print(f"Разобрано команд: {len(program)}")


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
