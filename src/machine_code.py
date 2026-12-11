"""Упаковка полей команд в машинный код."""

from src.isa import FORMATS, OPCODE_BITS, Instruction

BYTE_ORDER = "little"
BY_OPCODE = {spec.code: spec for spec in FORMATS.values()}


def encode(instruction):
    """Записать код операции в младшие биты и дописать поля по порядку."""
    bits = instruction.spec.code
    shift = OPCODE_BITS
    for value, (_, width) in zip(instruction.values, instruction.spec.operands):
        bits |= value << shift
        shift += width
    return bits.to_bytes(instruction.spec.size, BYTE_ORDER)


def mask(width):
    """Получить маску для unsigned поля заданной ширины."""
    return (1 << width) - 1


def decode(cells, pc, end):
    """Декодировать ровно одну команду из общей памяти."""
    opcode = cells[pc] & mask(OPCODE_BITS)
    spec = BY_OPCODE.get(opcode)
    if spec is None:
        raise ValueError(f"адрес {pc}: неизвестный код операции {opcode}")
    next_pc = pc + spec.size
    if next_pc > end:
        raise ValueError(f"адрес {pc}: неполная команда")
    try:
        raw = bytes(cells[pc:next_pc])
    except ValueError as error:
        raise ValueError(f"адрес {pc}: код команды содержит не байт") from error
    bits = int.from_bytes(raw, BYTE_ORDER)
    values = []
    shift = OPCODE_BITS
    for _, width in spec.operands:
        values.append((bits >> shift) & mask(width))
        shift += width
    if bits >> shift:
        raise ValueError(f"адрес {pc}: ненулевые резервные биты")
    return Instruction(spec, tuple(values)), next_pc
