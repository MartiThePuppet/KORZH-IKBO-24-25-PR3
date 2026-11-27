"""Pack instructions as little-endian byte sequences."""

from .isa import (
    BYTE_ORDER, LAYOUT, OPCODE_BITS, Instruction, Opcode,
)

OPCODE_MASK = (1 << OPCODE_BITS) - 1


def encode(instruction: Instruction) -> bytes:
    """Place each operand immediately above the previous field."""
    size, widths = LAYOUT[instruction.opcode]
    word = int(instruction.opcode)
    shift = OPCODE_BITS
    for value, width in zip(instruction.operands, widths):
        word |= value << shift
        shift += width
    return word.to_bytes(size, BYTE_ORDER)


def compile_program(instructions: list[Instruction]) -> bytes:
    """Concatenate the encoded instructions without a header."""
    return b"".join(map(encode, instructions))


def decode(program: bytes, pc: int) -> tuple[Instruction, int]:
    """Decode one instruction and return the next byte offset."""
    try:
        opcode = Opcode(program[pc] & OPCODE_MASK)
    except (IndexError, ValueError) as exc:
        message = f"Неизвестная или отсутствующая команда: {pc}"
        raise ValueError(message) from exc
    size, widths = LAYOUT[opcode]
    end = pc + size
    if end > len(program):
        raise ValueError(f"Неполная команда по адресу {pc}")
    word = int.from_bytes(program[pc:end], BYTE_ORDER) >> OPCODE_BITS
    operands = []
    for width in widths:
        operands.append(word & ((1 << width) - 1))
        word >>= width
    if word:
        raise ValueError(f"Ненулевые резервные биты по адресу {pc}")
    return Instruction(opcode, tuple(operands)), end
