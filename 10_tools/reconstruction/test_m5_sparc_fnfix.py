#!/usr/bin/env python3
"""synthetic tests of the pure parts of m5_sparc_fnfix.py (plan 823)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_fnfix as F


class Targets(unittest.TestCase):
    def test_wdisp(self):
        self.assertEqual(F.obj_target('WDISP30', 0x40000010, None, 0x100, 4), 0x140)
        self.assertEqual(F.obj_target('WDISP30', 0x7fffffff, None, 0x100, 4), 0xfc)        # -1 word
        self.assertEqual(F.obj_target('WDISP22', 0x10bffffe, None, 0x100, 4), 0xf8)        # disp22 -2
        self.assertEqual(F.obj_target('WDISP30', 0x7fffffff, None, 0, 4), 0xfffffffc)      # 32-bit wrap

    def test_hi_lo_pair_and_vanilla(self):
        self.assertIsNone(F.obj_target('HI22', 0x03000000, None, 0, 4))                   # no PAIR
        self.assertEqual(F.obj_target('HI22', 0x03000001, dict(address=0x24), 0, 4), 0x424)
        self.assertEqual(F.obj_target('LO10', 0x90122024, dict(address=0x1), 0, 4), 0x424)
        self.assertEqual(F.obj_target('VANILLA', 0x12345678, None, 0, 4), 0x12345678)
        self.assertEqual(F.obj_target('VANILLA', 0x1234, None, 0, 2), 0x1234)
        self.assertIsNone(F.obj_target('SECTDIFF', 0, None, 0, 4))

    def test_map(self):
        img = {'_a': {0x10}, '_b': {0x10}, '_c': {0x20}, '_d': {0x30, 0x40}}.get
        ia = lambda n: img(n) or set()
        self.assertEqual(F.map_target(['_a'], ia), (0x10, 'symbol _a'))
        self.assertEqual(F.map_target(['_a', '_b'], ia), (0x10, 'symbol _a,_b'))           # agreeing aliases
        self.assertEqual(F.map_target(['_a', '_c'], ia)[0], None)                         # conflicting aliases
        self.assertEqual(F.map_target(['_d'], ia)[0], None)                               # several image addresses
        self.assertEqual(F.map_target(['_e'], ia)[0], None)                               # not in the image
        self.assertEqual(F.map_target([], ia), (None, 'no object symbol at the target'))

    def test_expected(self):
        self.assertEqual(F.expected('WDISP30', 0xf0049ae4, 0xf0049858, 4), 0xa3)         # plan 820.6 example
        self.assertIsNone(F.expected('WDISP22', 0x10000000, 0, 4))                      # out of disp22 range
        self.assertEqual(F.expected('HI22', 0xf0133c00, 0, 4), 0xf0133c00 >> 10)
        self.assertEqual(F.expected('LO10', 0xf01341dc, 0, 4), 0x1dc)
        self.assertEqual(F.expected('VANILLA', 0x12345678, 0, 2), 0x5678)


class Verdicts(unittest.TestCase):
    def test_rule(self):
        self.assertEqual(F.verdict(1, 0, [], set()), 'DIFF')
        self.assertEqual(F.verdict(0, 1, [], set()), 'DIFF')
        self.assertEqual(F.verdict(0, 0, [], {'fail'}), 'DIFF')
        self.assertEqual(F.verdict(0, 0, ['x'], set()), 'MATCH_UNVERIFIED')
        self.assertEqual(F.verdict(0, 0, [], {'unverified'}), 'MATCH_UNVERIFIED')
        self.assertEqual(F.verdict(0, 0, [], {'ok', 'literal', 'placement-only'}), 'MATCH')

    def test_supports(self):
        f = lambda st, b=0, r=0, u=(), d=None: dict(status=st, byte_differences=b, refs_differ=r, refs_unverified=list(u), data_sections=d or {})
        base = f('size-equal-DIFF', 2, 1, ['x'], {'2': 'unverified'})
        self.assertTrue(F.supports(f('same'), base))
        self.assertTrue(F.supports(f('size-equal-MATCH_UNVERIFIED', u=['x'], d={'2': 'unverified'}), base))
        self.assertTrue(F.supports(f('same', d={'3': 'literal'}), base))                  # literal is not unverified
        self.assertFalse(F.supports(f('size-equal-MATCH_UNVERIFIED', d={'3': 'unverified'}), base))
        self.assertFalse(F.supports(f('size-equal-DIFF', 0, 1), base))


if __name__ == '__main__':
    unittest.main()
