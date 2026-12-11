"""Упаковка полей команд в машинный код."""

from src.isa import OPCODE_BITS

BYTE_ORDER = "little"


def encode(instruction):
    """Записать код операции в младшие биты и дописать поля по порядку."""
    bits = instruction.spec.code
    shift = OPCODE_BITS
    for value, (_, width) in zip(instruction.values, instruction.spec.operands):
        bits |= value << shift
        shift += width
    return bits.to_bytes(instruction.spec.size, BYTE_ORDER)
