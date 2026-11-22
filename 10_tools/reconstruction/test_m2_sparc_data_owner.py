#!/usr/bin/env python3
"""Synthetic tests of m2_sparc_data_owner (plan 798.2 step 7 (g)): decoder stops/writes and the fixed point audit."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_data_owner as M

G2, G3, O0, O1, O2, O7 = 2, 3, 8, 9, 10, 15


def f3(op, rd, op3, rs1, simm):
    return (op << 30) | (rd << 25) | (op3 << 19) | (rs1 << 14) | (1 << 13) | (simm & 0x1fff)


def sethi(rd, value):
    return (rd << 25) | (4 << 22) | (value >> 10)


def br(cond, a=0, disp=4):
    return (a << 29) | (cond << 25) | (2 << 22) | (disp & 0x3fffff)


CALL = (1 << 30) | 16
NOP = 0x01000000
HI = 0xf0111000
ld = lambda rd, rs1, imm: f3(3, rd, 0x00, rs1, imm)
orr = lambda rd, rs1, imm: f3(2, rd, 0x02, rs1, imm)


def refs(words):
    return M.scan(words, lambda i: True, lambda j: False)


class Decoder(unittest.TestCase):
    def test_pairs_and_call(self):
        self.assertEqual(M.writes(f3(3, G2, 0x13, O0, 0)), {2, 3})      # ldda writes the pair
        self.assertEqual(M.writes(f3(3, O0, 0x03, O1, 0)), {8, 9})      # ldd
        self.assertEqual(M.writes(CALL), {15})

    def test_stops(self):
        for op3 in (0x31, 0x39, 0x3a, 0x3c, 0x3d):                     # wrpsr rett Ticc save restore
            self.assertIsNone(M.writes(f3(2, 0, op3, 0, 0)), hex(op3))
        self.assertIsNone(M.writes(0))                                  # unimp

    def test_use_whitelist(self):
        self.assertIsNone(M.use(ld(O1, O0, 0x400), O0))                 # not a %lo immediate
        self.assertIsNone(M.use(f3(3, O1, 0x10, O0, 4), O0))            # lda: alternate space
        self.assertIsNone(M.use(f3(3, 0, 0x26, O0, 4), O0))             # stdfq
        self.assertEqual(M.use(f3(3, 0, 0x25, O0, 0xcc), O0), ('mem', 0xcc))   # st %fsr
        self.assertEqual(M.use(orr(O0, O0, 0x38), O0), ('addr', 0x38))
        self.assertIsNone(M.use(f3(2, 0, 0x14, O0, 4), O0))             # cmp (subcc)

    def test_scan(self):
        self.assertEqual([r[2] for r in refs([sethi(O0, HI), ld(O1, O0, 0x10), ld(O2, O0, 0x20)])], [HI + 0x10, HI + 0x20])
        self.assertEqual(refs([sethi(G3, HI), f3(3, G2, 0x13, O0, 0), orr(O0, G3, 0x10)]), [])     # ldda clobbers %g3
        self.assertEqual(refs([sethi(O7, HI), CALL, orr(O0, O7, 0x10)]), [])                         # call writes %o7 first
        self.assertEqual(refs([sethi(O0, HI), f3(2, 0, 0x3a, 0, 0), ld(O1, O0, 4)]), [])            # Ticc stops
        self.assertEqual(refs([sethi(O0, HI), f3(2, 0, 0x31, 0, 0), ld(O1, O0, 4)]), [])            # wrpsr stops
        self.assertEqual(refs([sethi(O0, HI), f3(2, 0, 0x39, O7, 8), ld(O1, O0, 4)]), [])           # rett: slot not read
        self.assertEqual([r[2] for r in refs([sethi(O0, HI), br(9), ld(O1, O0, 4), ld(O1, O0, 8)])], [HI + 4])   # slot, then stop
        self.assertEqual(refs([sethi(O0, HI), br(8, a=1), ld(O1, O0, 4)]), [])                      # b,a stops at once
        self.assertEqual([r[2] for r in refs([sethi(O0, HI), ld(O0, O0, 4), ld(O1, O0, 8)])], [HI + 4])  # use, then overwritten

    def test_slot_rule(self):
        self.assertTrue(M.slot_start_allowed('cond'))
        for t in ('cond,a', 'ba', 'call', 'jmpl', 'bn,a'):
            self.assertFalse(M.slot_start_allowed(t), t)
        self.assertEqual(M.transfer(br(9)), 'cond')
        self.assertEqual(M.transfer(br(9, a=1)), 'cond,a')
        self.assertEqual(M.transfer(br(8, a=1)), 'ba,a')


class FixedPoint(unittest.TestCase):
    def test_indirect_contradiction(self):
        A, B = ('tok', 'A'), ('tok', 'B')
        callers = {2: [1, 3], 3: [4], 4: [3]}          # A(1) -> p(2); z(3) -> p; z <-> q(4)
        words = {3: [100]}                              # an item owned by B points at z
        io = lambda w: B if w == 100 else None
        fixed0 = {1: A, 2: A}                           # p kept from plan 797
        res, rounds, fixed = M.solve([3, 4], fixed0, callers, words, lambda f: io)
        self.assertEqual(res, {3: B, 4: B})
        owner = {1: A, 2: A, 3: B, 4: B}
        edge, data, recomp = M.audit(owner, {1}, callers, words, io, [2, 3, 4])
        self.assertIn((3, 2), edge)
        self.assertIn(2, recomp)

    def test_data_only_and_pending(self):
        B = ('tok', 'B')
        io = lambda w: B if w == 101 else None
        res, _, _ = M.solve([5, 6, 7], {}, {}, {5: [101], 6: [102], 7: [101, 102]}, lambda f: io)
        self.assertEqual(res, {5: B, 6: ('unassigned',), 7: ('unassigned',)})    # callerless with owned data: assigned

    def test_order(self):
        A = ('tok', 'A')
        callers = {2: [1], 3: [2], 4: [3, 9]}
        a, _, _ = M.solve([2, 3, 4], {1: A}, callers, {}, lambda f: (lambda w: None))
        b, _, _ = M.solve([2, 3, 4], {1: A}, callers, {}, lambda f: (lambda w: None), order=[4, 3, 2])
        self.assertEqual(a, b)


if __name__ == '__main__':
    unittest.main()
