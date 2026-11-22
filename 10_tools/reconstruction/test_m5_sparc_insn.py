#!/usr/bin/env python3
"""synthetic tests of the pure parts of m5_sparc_insn.py (plan 820)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_insn as M
import sparc_disasm as D
import sparc_reloc as R


def f3(op, rd, op3, rs1, i, x, asi=0):
    w = (op << 30) | (rd << 25) | (op3 << 19) | (rs1 << 14) | (i << 13)
    return w | (x & 0x1fff) if i else w | (asi << 5) | (x & 31)


def f2(a, cond, op2, disp):
    return (a << 29) | (cond << 25) | (op2 << 22) | (disp & 0x3fffff)


d = D.decode
O0, O1, O2, O3, L0, I0, I1 = 8, 9, 10, 11, 16, 24, 25


class Fields(unittest.TestCase):
    def test_active(self):
        self.assertEqual(M.active_fields(d(0x40000001)), {'op', 'disp30'})
        self.assertEqual(M.active_fields(d(f2(0, 1, 2, 4))), {'op', 'op2', 'cond', 'a', 'disp22'})
        self.assertEqual(M.active_fields(d(f2(0, O1, 4, 1))), {'op', 'op2', 'rd', 'imm22'})
        self.assertIn('asi', M.active_fields(d(f3(3, O0, 0x10, 0, 0, 0, asi=4))))
        self.assertNotIn('asi', M.active_fields(d(f3(3, O0, 0x00, 0, 0, 0, asi=4))))

    def test_sethi_rd_is_not_opcode(self):                     # _iupdat 0xf004e690: rd overlaps cond
        x, y = d(f2(0, O1, 4, 0xfc00 >> 10)), d(f2(0, O3, 4, 0xfc00 >> 10))
        self.assertEqual(M.field_diff(x, y), ({'rd'}, False))
        self.assertEqual(M.pattern(x, y), 'P6')

    def test_reserved(self):
        x, y = d(f3(3, O0, 0, O1, 0, O2, asi=0)), d(f3(3, O0, 0, O1, 0, O2, asi=1))
        self.assertEqual(M.field_diff(x, y), (set(), True))
        self.assertEqual(M.pattern(x, y), 'other')


class Patterns(unittest.TestCase):
    def test_p3_restore(self):
        plain, out = d(0x81e80000), d(f3(2, O0, 0x3d, 0, 0, O0))
        self.assertEqual((out['text'], M.pattern(plain, out), M.pattern(out, plain)), ('restore\t%g0,%o0,%o0', 'P3', 'P3'))
        self.assertEqual(M.pattern(plain, d(f3(2, O0, 0x3d, 0, 0, O1))), 'P6')      # rs2 != rd: not P3, registers only

    def test_p1_swap(self):
        x, y = d(f3(2, 0, 0x14, O0, 0, L0)), d(f3(2, 0, 0x14, L0, 0, O0))       # _dup cmp %o0,%l0 / cmp %l0,%o0
        self.assertEqual(M.pattern(x, y), 'P1')
        self.assertEqual(M.pattern(d(f3(2, I1, 0x10, O1, 0, I1)), d(f3(2, I1, 0x10, I1, 0, O1))), 'P1')
        self.assertEqual(M.pattern(x, d(f3(2, O1, 0x14, L0, 0, O0))), 'P6')        # rd differs too

    def test_p2_load_sign(self):
        x, y = d(f3(3, O0, 0x02, L0, 1, 0x2e)), d(f3(3, O0, 0x0a, L0, 1, 0x2e))   # _rip_output lduh/ldsh
        self.assertEqual(M.pattern(x, y), 'P2')
        self.assertEqual(M.pattern(x, d(f3(3, O0, 0x0a, L0, 1, 0x30))), 'other')   # offset differs too
        self.assertEqual(M.pattern(d(f3(3, O0, 0x01, L0, 1, 0)), d(f3(3, O0, 0x02, L0, 1, 0))), 'other')   # width is not P2

    def test_p4_branch(self):
        self.assertEqual(M.pattern(d(f2(0, 1, 2, 5)), d(f2(0, 9, 2, 7))), 'P4')   # be / bne, displacement may differ
        self.assertEqual(M.pattern(d(f2(0, 1, 2, 5)), d(f2(1, 9, 2, 5))), 'other')  # annul differs

    def test_p5_p6_and_mask(self):
        x, y = d(f3(2, O0, 0, O0, 1, 4)), d(f3(2, O0, 0, O0, 1, 0x1dc))
        self.assertEqual(M.pattern(x, y), 'P5')
        self.assertIsNone(M.pattern(x, y, R.MASK['LO10']))                          # field masked: equal outside
        self.assertEqual(M.pattern(x, d(f3(2, O1, 0, O0, 1, 4))), 'P6')
        self.assertEqual(M.pattern(x, x), None)

    def test_precedence(self):
        # a restore pair that is also a register difference is P3, not P6
        self.assertEqual(M.pattern(d(f3(2, 0, 0x3d, 0, 0, 0)), d(f3(2, O1, 0x3d, 0, 0, O1))), 'P3')


class Maps(unittest.TestCase):
    def test_target_state(self):
        im = {0x10: 0xf0000010}
        self.assertEqual(M.target_state(im, 0x10, 0xf0000010), 'agree')
        self.assertEqual(M.target_state(im, 0x10, 0xf0000014), 'disagree')
        self.assertEqual(M.target_state(im, 0x14, 0xf0000014), 'unmapped')

    def test_runs_group(self):
        self.assertEqual(M.runs([0x10, 0x14, 0x20, 0x18]), [(0x10, 3), (0x20, 1)])
        self.assertEqual(M.group([('equal', 0, 3, 0, 3)]), 'G0')
        self.assertEqual(M.group([('equal', 0, 3, 0, 3), ('replace', 3, 5, 3, 5)]), 'G1')
        self.assertEqual(M.group([('replace', 3, 5, 3, 6)]), 'G2')
        self.assertEqual(M.group([('delete', 3, 4, 3, 3)]), 'G2')

    def test_slot(self):
        self.assertTrue(M.has_slot(d(0x40000001)))
        self.assertTrue(M.has_slot(d(0x81c7e008)))           # ret
        self.assertTrue(M.has_slot(d(f2(0, 8, 2, 3))))
        self.assertFalse(M.has_slot(d(0x91d02008)))          # ta: no delay slot
        self.assertFalse(M.has_slot(d(0x01000000)))

    def test_key(self):
        x = d(f3(2, O1, 2, O1, 1, 0))                        # object 'or %o1,0,%o1' before linking
        y = d(f3(2, O1, 2, O1, 1, 0x1c8))
        self.assertEqual((M.key_of(x, True), M.key_of(y, True)), ('mov', 'or'))
        self.assertEqual((M.key_of(x), M.key_of(y)), ('or', 'or'))

    def test_tables(self):
        ow = {0x100: 0x40, 0x104: 0x44}
        gw = {0xf0000100: 0xf0000040, 0xf0000104: 0xf0000048}
        im = {0x40: 0xf0000040, 0x44: 0xf0000044}
        tr, tm = M.pair_tables([(0x100, 2)], [(0xf0000100, 2)], ow, gw, im)
        self.assertEqual([e['state'] for e in tr[0]['entries']], ['agree', 'disagree'])
        self.assertEqual(tm, {0x100: 0xf0000100})
        tr, tm = M.pair_tables([(0x100, 2)], [], ow, gw, im)
        self.assertEqual((tr[0]['paired'], tr[0]['entries'], tm), (False, [], {}))
        tr, _ = M.pair_tables([(0x100, 1)], [(0xf0000100, 2)], ow, gw, im)
        self.assertEqual([e['state'] for e in tr[0]['entries']], ['agree', 'extra original'])

    def test_own_text_call(self):
        # _alloccg: object call 0x10c4 -> 0x1368 (field 0xa9); original 0xf0049858 -> 0xf0049ae4 (field 0xa3)
        F = 0x40000000 | ((0x1368 - 0x10c4) >> 2)
        mt = lambda v: (0xf0049ae4, 'symbol _alloccgblk') if v == 0x1368 else (None, 'no')
        self.assertEqual(M.own_text_expected('WDISP30', F, None, 0x10c4, 0xf0049858, mt), (0xa3, 'symbol _alloccgblk'))
        self.assertEqual(F & 0x3fffffff, 0xa9)               # the single-delta answer would be 0xa9
        self.assertEqual(M.own_text_expected('WDISP30', F, None, 0x10c0, 0xf0049858, mt), (None, 'no'))


if __name__ == '__main__':
    unittest.main()
