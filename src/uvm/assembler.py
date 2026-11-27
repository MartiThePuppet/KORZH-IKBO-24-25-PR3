"""Read CSV assembly and translate it to instruction objects."""

import csv
from pathlib import Path

from .isa import Instruction, Opcode


def assemble(path: Path) -> list[Instruction]:
    """Parse one instruction per nonempty row, reporting line numbers."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        instructions = []
        try:
            for row in reader:
                if any(map(str.strip, row)):
                    instructions.append(_parse_row(row))
        except (ValueError, csv.Error) as exc:
            raise ValueError(f"{path}:{reader.line_num}: {exc}") from exc
    return instructions


def _parse_row(row: list[str]) -> Instruction:
    mnemonic, *operands = map(str.strip, row)
    try:
        opcode = Opcode[mnemonic.upper()]
    except KeyError as exc:
        raise ValueError(f"Неизвестная команда: {mnemonic!r}") from exc
    values = tuple(_parse_number(operand) for operand in operands)
    return Instruction(opcode, values)


def _parse_number(operand: str) -> int:
    base = 16 if operand.lower().startswith("0x") else 10
    return int(operand, base)
