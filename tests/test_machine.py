"""Exercise execution through the binary instruction format."""

import unittest
from pathlib import Path

from src.uvm.assembler import assemble
from src.uvm.codec import compile_program
from src.uvm.machine import Machine


def run_example(name: str) -> Machine:
    """Assemble and run a CSV example on a fresh machine."""
    machine = Machine()
    machine.run(compile_program(assemble(Path("examples") / name)))
    return machine


class MachineTests(unittest.TestCase):
    def test_copy_array(self):
        machine = run_example("copy.csv")
        self.assertEqual(machine.memory[20:23], [42, 65535, 0x12345678])
        self.assertEqual(machine.memory[40:43], machine.memory[20:23])
        self.assertEqual(machine.stack, [])

    def test_bswap(self):
        machine = run_example("bswap.csv")
        self.assertEqual(machine.memory[725], 0x12345678)
        self.assertEqual(machine.memory[114], 0x78563412)
        self.assertEqual(machine.stack, [])

    def test_vectors(self):
        expected = {
            "a": (0x78563412, 0x04030201, 0x44332211, 0xDDCCBBAA,
                  0xEFBEADDE, 0x01000000, 0x00000001, 0xEFCDAB89),
            "b": (0, 0xFFFFFFFF, 0x80, 0x80000000,
                  0xFF, 0xFF000000, 0xFFFFFF7F, 0x7FFFFFFF),
            "c": (0xAB0000AB, 0x01020201, 0xFF00FF00, 0x00FF00FF,
                  0x00020100, 0xAABBCCFF, 0x12123434, 0x56341200),
        }
        for suffix, vector in expected.items():
            with self.subTest(vector=suffix):
                machine = run_example(f"vector-{suffix}.csv")
                self.assertEqual(tuple(machine.memory[512:520]), vector)
                self.assertEqual(machine.stack, [])

    def test_invalid_binary(self):
        for data in (b"\x00", b"\x07", b"\x84", b"\x04"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                Machine().run(data)
