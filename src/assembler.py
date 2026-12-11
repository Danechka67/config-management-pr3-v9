"""Разбор JSON в список инструкций УВМ."""

import json

from src.isa import FORMATS, Instruction, fits


def parse_instruction(record):
    """Проверить мнемонику, имена операндов и пределы каждого поля."""
    if not isinstance(record, dict):
        raise ValueError("ожидается объект JSON")
    name = record.get("op")
    if not isinstance(name, str) or name not in FORMATS:
        raise ValueError(f"неизвестная команда: {name!r}")
    spec = FORMATS[name]
    if record.keys() - {"op"} != {key for key, _ in spec.operands}:
        expected = ", ".join(key for key, _ in spec.operands)
        raise ValueError(f"{name}: ожидаются поля op, {expected}")
    values = []
    for key, width in spec.operands:
        value = record[key]
        if not fits(value, width):
            raise ValueError(f"{key}: ожидается целое от 0 до {(1 << width)-1}")
        values.append(value)
    return Instruction(spec, tuple(values))


def unique_fields(pairs):
    """Отклонить дубли полей JSON до формирования инструкции."""
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"поле {key!r} повторяется")
        record[key] = value
    return record


def parse_program(source):
    """Разобрать массив команд с диагностикой номера команды."""
    records = json.loads(source, object_pairs_hook=unique_fields)
    if not isinstance(records, list):
        raise ValueError("программа должна быть массивом JSON")
    program = []
    for index, record in enumerate(records, start=1):
        try:
            program.append(parse_instruction(record))
        except ValueError as error:
            raise ValueError(f"команда {index}: {error}") from error
    return program
