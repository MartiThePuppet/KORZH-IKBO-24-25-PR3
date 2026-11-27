"""Execute a binary program and export a CSV memory range."""

import argparse
import csv
import sys
from pathlib import Path

from .machine import Machine, validate_address


def write_dump(path: Path, memory: list[int], start: int, end: int) -> None:
    """Write the inclusive address range as decimal address,value rows."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("address", "value"))
        addresses = range(start, end + 1)
        writer.writerows((index, memory[index]) for index in addresses)


def main() -> int:
    """Read binary code, execute it and save the requested slice."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    parser.add_argument("program", type=Path)
    parser.add_argument("dump", type=Path)
    parser.add_argument("start", type=int, help="Первый адрес")
    parser.add_argument("end", type=int, help="Последний адрес включительно")
    args = parser.parse_args()
    try:
        validate_address(args.start)
        validate_address(args.end)
        if args.start > args.end:
            raise ValueError("Начало диапазона больше конца")
        machine = Machine()
        machine.run(args.program.read_bytes())
        write_dump(args.dump, machine.memory, args.start, args.end)
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
