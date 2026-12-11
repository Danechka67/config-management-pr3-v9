"""Двоичная спецификация команд и промежуточное представление."""

from dataclasses import dataclass

OPCODE_BITS = 6
ADDRESS_BITS = 17
OFFSET_BITS = 15
CONSTANT_BITS = 11
BYTE_BITS = 8
ZERO = 0


@dataclass(frozen=True)
class Format:
    """Описание кода команды, размера и операндов в порядке B–E."""

    code: int
    size: int
    operands: tuple[tuple[str, int], ...]


FORMATS = {
    "load": Format(44, 5, (("value", CONSTANT_BITS), ("dest", ADDRESS_BITS))),
    "read": Format(38, 7, (("base", ADDRESS_BITS), ("dest", ADDRESS_BITS),
                           ("offset", OFFSET_BITS))),
    "store": Format(53, 5, (("dest", ADDRESS_BITS), ("source", ADDRESS_BITS))),
    "asr": Format(11, 9, (("offset", OFFSET_BITS), ("dest", ADDRESS_BITS),
                          ("left", ADDRESS_BITS), ("right", ADDRESS_BITS))),
}


@dataclass(frozen=True)
class Instruction:
    """Команда с кодом операции A и значениями остальных полей."""

    spec: Format
    values: tuple[int, ...]

    def fields(self):
        """Сопоставить коду операции и операндам буквы спецификации."""
        return dict(zip("ABCDE", (self.spec.code, *self.values)))


def fits(value, width):
    """Проверить, помещается ли целое без знака в поле указанной ширины."""
    exclusive_limit = 1 << width
    return type(value) is int and ZERO <= value < exclusive_limit
