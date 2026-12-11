"""Общая память команд и данных и цикл интерпретатора."""

from src.isa import ADDRESS_BITS, FORMATS, ZERO
from src.machine_code import decode

MEMORY_SIZE = 1 << ADDRESS_BITS
LAST_ADDRESS = MEMORY_SIZE - 1


class Machine:
    """УВМ с целочисленными ячейками, общими для команд и данных."""

    def __init__(self, code):
        """Загрузить байты программы в начальные адреса памяти."""
        if len(code) > MEMORY_SIZE:
            raise ValueError("программа не помещается в память")
        self.cells = [ZERO] * MEMORY_SIZE
        self.cells[:len(code)] = code
        self.end = len(code)
        self.handlers = {
            FORMATS["load"].code: self.write,
            FORMATS["read"].code: self.read_offset,
            FORMATS["store"].code: self.copy,
            FORMATS["asr"].code: self.shift_right,
        }

    def run(self):
        """Декодировать и выполнять команды до конца программы."""
        pc = ZERO
        while pc < self.end:
            instruction, next_pc = decode(self.cells, pc, self.end)
            handler = self.handlers.get(instruction.spec.code)
            if handler is None:
                raise ValueError(f"адрес {pc}: команда пока не поддерживается")
            handler(*instruction.values)
            pc = next_pc

    def checked(self, address):
        """Проверить адрес, в том числе вычисленный через указатель."""
        if not ZERO <= address <= LAST_ADDRESS:
            raise ValueError(f"адрес вне памяти: {address}")
        return address

    def read(self, address):
        """Получить целое по адресу."""
        return self.cells[self.checked(address)]

    def write(self, value, dest):
        """Записать целое по адресу."""
        self.cells[self.checked(dest)] = value

    def read_offset(self, base, dest, offset):
        """Выполнить mem[dest] = mem[mem[base] + offset]."""
        self.write(self.read(self.read(base) + offset), dest)

    def copy(self, dest, source):
        """Выполнить mem[dest] = mem[source]."""
        self.write(self.read(source), dest)

    def shift_right(self, offset, dest, left, right):
        """Арифметически сдвинуть первый операнд и записать результат."""
        value = self.read(self.read(left))
        count = self.read(self.read(right) + offset)
        if count < ZERO:
            raise ValueError(f"отрицательный сдвиг: {count}")
        self.write(value >> count, dest)
