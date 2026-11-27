"""Instruction layout for variant 12."""

from dataclasses import dataclass
from enum import IntEnum

BYTE_ORDER = "little"
WORD_BYTES = 4
OPCODE_BITS = 3
BITS_PER_BYTE = 8
WORD_BITS = WORD_BYTES * BITS_PER_BYTE
WORD_MAX = (1 << WORD_BITS) - 1
MIN_FIELD = 0


class Opcode(IntEnum):
    """Numeric instruction codes."""

    PUSH = 7
    LOAD = 2
    STORE = 4
    BSWAP = 5


LAYOUT = {
    Opcode.PUSH: (5, (32,)),
    Opcode.LOAD: (2, (7,)),
    Opcode.STORE: (1, ()),
    Opcode.BSWAP: (3, (13, 7)),
}


@dataclass(frozen=True)
class Instruction:
    """An opcode and its ordered operands."""

    opcode: Opcode
    operands: tuple[int, ...]

    def __post_init__(self) -> None:
        _, widths = LAYOUT[self.opcode]
        if len(self.operands) != len(widths):
            message = f"{self.opcode.name}: ожидается {len(widths)} полей"
            raise ValueError(message)
        for name, value, width in zip("BC", self.operands, widths):
            limit = 1 << width
            if not MIN_FIELD <= value < limit:
                raise ValueError(f"Поле {name} не помещается в {width} бит")

    def fields(self) -> str:
        """Return the A/B/C notation used by the specification."""
        values = (int(self.opcode), *self.operands)
        return ", ".join(f"{key}={val}" for key, val in zip("ABC", values))
