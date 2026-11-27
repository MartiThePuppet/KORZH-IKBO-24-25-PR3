"""Pack instructions as little-endian byte sequences."""

from .isa import BYTE_ORDER, LAYOUT, OPCODE_BITS, Instruction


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
