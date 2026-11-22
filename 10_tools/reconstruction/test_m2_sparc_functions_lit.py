#!/usr/bin/env python3
"""Synthetic tests of the plan 806 use classification and rule S grammar (plan 806.2 step 6)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_functions_lit as M
from m2_sparc_functions import kind_of

NOP, RET, RESTORE = 0x01000000, 0x81c7e008, 0x81e80000


def orimm(rd, rs1, imm):
    return (2 << 30) | (rd << 25) | (0x02 << 19) | (rs1 << 14) | (1 << 13) | (imm & 0x1fff)


def mov(rd, rs2):                      # or %g0,rs2,rd
    return (2 << 30) | (rd << 25) | (0x02 << 19) | rs2


def call(d):
    return 0x40000000 | (d & 0x3fffffff)


BLE = 0x04800000 | 3                   # ble +3
O0, O2, O3, L0 = 8, 10, 11, 16


def cls(ws, j):
    return M.classify_use(ws, [kind_of(w, False) for w in ws], j)


class Uses(unittest.TestCase):
    def test_in_call_slot(self):
        self.assertEqual(cls([call(10), orimm(O3, O3, 0x174), RET, RESTORE], 1), 'call argument')
        self.assertEqual(cls([call(10), orimm(L0, L0, 0x174), RET, RESTORE], 1), 'other')

    def test_forward_to_call(self):
        self.assertEqual(cls([orimm(O0, O0, 4), call(10), NOP], 0), 'call argument')

    def test_copy_in_slot(self):
        self.assertEqual(cls([orimm(O2, O2, 0x3c8), call(10), mov(O3, O2)], 0), 'call argument')
        self.assertEqual(cls([orimm(L0, L0, 1), call(10), mov(O3, L0)], 0), 'call argument')
        self.assertEqual(cls([orimm(L0, L0, 1), call(10), NOP], 0), 'other')

    def test_overwritten(self):
        self.assertEqual(cls([orimm(O0, O0, 4), orimm(O0, 0, 5), call(10), NOP], 0), 'other')

    def test_copy_alias(self):
        self.assertEqual(cls([orimm(L0, L0, 1), orimm(O0, L0, 0), call(10), NOP], 0), 'call argument')   # or %l0,0,%o0

    def test_stops(self):
        self.assertEqual(cls([orimm(O0, O0, 4), BLE, NOP, call(10), NOP], 0), 'other')
        self.assertEqual(cls([orimm(O0, O0, 4), RESTORE, call(10), NOP], 0), 'other')
        self.assertEqual(cls([BLE, orimm(O0, O0, 4), call(10), NOP], 1), 'other')     # slot of a branch


class Literal(unittest.TestCase):
    def test_grammar(self):
        self.assertTrue(M.literal_ok(b'hw bcopy failed\0\0\0\0'))
        self.assertTrue(M.literal_ok(b'fp %x\n\0next one\0\0'))           # LF, unaligned second string
        self.assertFalse(M.literal_ok(b'abc\0'))                          # first string too short
        self.assertFalse(M.literal_ok(b'abcd\x01\0'))                     # non-printable byte
        self.assertFalse(M.literal_ok(b'abcd\0\0\x9d\xe3\xbf\x98'))      # code after the padding
        self.assertFalse(M.literal_ok(b'abcdef'))                         # no NUL
        self.assertFalse(M.literal_ok(b'\0\0\0\0'))


if __name__ == '__main__':
    unittest.main()
