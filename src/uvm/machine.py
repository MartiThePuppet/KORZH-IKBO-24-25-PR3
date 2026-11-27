"""Stack machine with separate instruction and data memory."""

from .codec import decode
from .isa import Instruction, Opcode

ADDRESS_BITS = 13
MEMORY_SIZE = 1 << ADDRESS_BITS
FIRST_ADDRESS = 0


class Machine:
    """Execute instructions over initially zeroed data memory."""

    def __init__(self) -> None:
        self.memory = [0] * MEMORY_SIZE
        self.stack: list[int] = []

    def run(self, program: bytes) -> None:
        """Decode and execute until the last byte has been consumed."""
        pc = FIRST_ADDRESS
        while pc < len(program):
            instruction, next_pc = decode(program, pc)
            try:
                self._execute(instruction)
            except ValueError as exc:
                raise ValueError(f"Команда по адресу {pc}: {exc}") from exc
            pc = next_pc

    def _pop(self) -> int:
        if not self.stack:
            raise ValueError("Стек пуст")
        return self.stack.pop()

    def _execute(self, instruction: Instruction) -> None:
        opcode = instruction.opcode
        if opcode == Opcode.PUSH:
            value, = instruction.operands
            self.stack.append(value)
        elif opcode == Opcode.LOAD:
            offset, = instruction.operands
            address = self._pop() + offset
            validate_address(address)
            self.stack.append(self.memory[address])
        elif opcode == Opcode.STORE:
            value = self._pop()
            address = self._pop()
            validate_address(address)
            self.memory[address] = value
        else:
            raise ValueError(f"Команда {opcode.name} ещё не реализована")


def validate_address(address: int) -> None:
    """Reject addresses outside the data memory."""
    if not FIRST_ADDRESS <= address < MEMORY_SIZE:
        raise ValueError(f"Адрес вне памяти: {address}")
