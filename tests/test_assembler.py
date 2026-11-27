"""Check the examples and validation of CSV instructions."""

import tempfile
import unittest
from pathlib import Path

from src.uvm.assembler import assemble
from src.uvm.codec import compile_program


class AssemblerTests(unittest.TestCase):
    def test_specification_fields(self):
        instructions = assemble(Path("examples/spec.csv"))
        self.assertEqual([item.fields() for item in instructions], [
            "A=7, B=707", "A=2, B=90", "A=4", "A=5, B=725, C=14",
        ])

    def test_specification_bytes(self):
        program = compile_program(assemble(Path("examples/spec.csv")))
        self.assertEqual(program, bytes.fromhex("1F16000000 D202 04 AD160E"))

    def test_invalid_rows(self):
        rows = ["noop", "store,1", "push", "load,128", "bswap,1,-1"]
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "invalid.csv"
            for row in rows:
                with self.subTest(row=row):
                    source.write_text(f"\n{row}\n", encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, ":2:"):
                        assemble(source)
