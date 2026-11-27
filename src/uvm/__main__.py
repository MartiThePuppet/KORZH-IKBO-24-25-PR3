"""Command-line entry point for the assembler."""

import argparse
import sys
from pathlib import Path

from .assembler import assemble


def main() -> int:
    """Parse the source file and optionally display its instruction fields."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ — вариант 12")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    try:
        instructions = assemble(args.source)
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in instructions:
            print(instruction.fields())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
