#!/usr/bin/env python3
"""Synthetic tests of the plan 804 flow model and judgement (plan 804.2 step 4)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_functions as M

BASE = 0x1000
NOP, SAVE, RET, RETL, RESTORE = 0x01000000, 0x9de3bfa0, 0x81c7e008, 0x81c3e008, 0x81e80000
ADD_O7 = (2 << 30) | (15 << 25) | (15 << 14) | (1 << 13) | 8            # add 8,%o7,%o7
JMP_G1 = (2 << 30) | (0x38 << 19) | (1 << 14) | (1 << 13)               # jmp %g1
RETT = (2 << 30) | (0x39 << 19) | (31 << 14) | (1 << 13) | 8
TA = (2 << 30) | (8 << 25) | (0x3a << 19) | (1 << 13) | 8               # ta 8


def call(d):
    return 0x40000000 | (d & 0x3fffffff)


def br(op, d):
    return op | (d & 0x3fffff)


BA, BA_A, BNE, BNE_A, BN, BN_A = 0x10800000, 0x30800000, 0x12800000, 0x32800000, 0x00800000, 0x20800000


def code(ws, tables=None, unimp=(), longs=()):
    inv = [w == 0 or i in unimp or i in longs for i, w in enumerate(ws)]
    return M.Code(ws, inv, tables or {}, unimp=unimp, base=BASE)


def run(ws, end=None, entries=None, tables=None, unimp=(), longs=()):
    c = code(ws, tables, unimp, longs)
    end = len(ws) if end is None else end
    r = M.analyze(c, 0, end, entries or {0})
    return r, M.verdict(r, 0, end, 0, 0, 0)


class Flow(unittest.TestCase):
    def test_leaf(self):
        self.assertEqual(run([SAVE, NOP, RET, RESTORE])[1], (True, []))

    def test_falls_into_next_entry(self):
        r, v = run([SAVE, NOP, NOP], end=2, entries={0, 2})
        self.assertIn('falls into entry', v[1])

    def test_tail_branch(self):
        r, v = run([br(BA, 3), NOP, RETL, NOP], end=2, entries={0, 3})
        self.assertIn('tail branch', v[1])

    def test_ba_a_skips_slot(self):
        r, v = run([br(BA_A, 2), 0, RETL, NOP])
        self.assertNotIn('invalid row', v[1])
        self.assertIn('unreached rows', v[1])

    def test_annulled_conditional(self):
        r, v = run([br(BNE_A, 4), NOP, RETL, NOP, RETL, NOP])
        self.assertEqual(v, (True, []))
        self.assertIn(1, r['slot'])

    def test_bn_and_bn_a(self):
        self.assertEqual(run([br(BN, 9), NOP, RETL, NOP])[1], (True, []))
        self.assertIn('unreached rows', run([br(BN_A, 9), NOP, RETL, NOP])[1][1])

    def test_slot_reached_normally(self):
        r, v = run([br(BNE, 1), NOP, RETL, NOP])
        self.assertIn(1, r['normal'])
        self.assertEqual(v, (True, []))

    def test_call_slot_writes_o7(self):
        self.assertIn('call return unresolved', run([SAVE, call(10), ADD_O7, RET, RESTORE])[1][1])

    def test_structure_return_metadata(self):
        r, v = run([SAVE, call(10), NOP, 8, RET, RESTORE], unimp=(3,))
        self.assertEqual(v, (True, []))
        self.assertIn(3, r['meta'])
        self.assertIn('invalid row', run([SAVE, call(10), NOP, 0, RET, RESTORE], unimp=(3,))[1][1])
        # a word with the unimp bit pattern that the listing shows as .long is not metadata but an invalid row
        self.assertIn('invalid row', run([SAVE, call(10), NOP, 8, RET, RESTORE], longs=(3,))[1][1])

    def test_transfer_in_slot(self):
        self.assertIn('transfer in slot', run([JMP_G1, RETT])[1][1])
        self.assertIn('transfer in slot', run([RETL, br(BA, 2), NOP])[1][1])

    def test_indirect_and_table(self):
        self.assertIn('indirect jump', run([JMP_G1, NOP])[1][1])
        ws = [JMP_G1, NOP, BASE + 16, BASE + 16, RETL, NOP]
        r, v = run(ws, tables={0: [2, 3]})
        self.assertEqual(v, (True, []))
        self.assertEqual(r['tabc'], {2, 3})

    def test_trap_and_rett(self):
        self.assertEqual(run([TA, RETL, NOP])[1], (True, []))
        self.assertEqual(run([RETT, NOP])[1], (True, []))

    def test_unreached_tail_nop(self):
        self.assertIn('unreached rows', run([RETL, NOP, NOP])[1][1])

    def test_outside_evidence(self):
        c = code([RETL, NOP])
        r = M.analyze(c, 0, 2, {0})
        self.assertEqual(M.verdict(r, 0, 2, 1, 0, 0)[1], ['incoming edge'])
        self.assertEqual(M.verdict(r, 0, 2, 0, 1, 0)[1], ['call into range'])
        self.assertEqual(M.verdict(r, 0, 2, 0, 0, 1)[1], ['data pointer into range'])


class Kinds(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(M.kind_of(RET, False), 'ret')
        self.assertEqual(M.kind_of(RETL, False), 'ret')
        self.assertEqual(M.kind_of(JMP_G1, False), 'ijmp')
        self.assertEqual(M.kind_of(JMP_G1, True), 'tjmp')
        self.assertEqual(M.kind_of((2 << 30) | (15 << 25) | (0x38 << 19) | (1 << 14), False), 'rcall')
        self.assertEqual(M.kind_of(RETT, False), 'rett')
        self.assertEqual(M.kind_of(TA, False), 'ticc')
        self.assertIsNone(M.kind_of(SAVE, False))


if __name__ == '__main__':
    unittest.main()
