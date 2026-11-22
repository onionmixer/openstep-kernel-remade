#!/usr/bin/env python3
"""Synthetic tests of the plan 802 rule (plan 802.2 step 3)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_boundaries_libs as M

ALL = {c: True for c in M.CONDS}


class Judge(unittest.TestCase):
    def test_all(self):
        self.assertEqual(M.judge(ALL), ('decided', []))

    def test_each_condition(self):
        for c in M.CONDS:
            st, failed = M.judge(dict(ALL, **{c: False}))
            self.assertEqual(failed, [c])
            self.assertEqual(st, 'candidate' if c == 'g' else 'no')

    def test_two_failures(self):
        self.assertEqual(M.judge(dict(ALL, b=False, g=False))[0], 'no')


class Pieces(unittest.TestCase):
    def test_sources(self):
        self.assertTrue(M.sources_ok([0x10, 0x14], {0x10, 0x14, 0x18}))
        self.assertFalse(M.sources_ok([0x10, 0x20], {0x10}))           # a live source reaches the rows
        self.assertTrue(M.sources_ok([], set()))

    def test_loose_sethi(self):
        base = 0x1000
        sethi = (1 << 30 >> 30) * 0 | (8 << 25) | (4 << 22) | (0xf0007f64 >> 10)          # sethi %hi(x),%o0
        orw = (2 << 30) | (8 << 25) | (0x02 << 19) | (8 << 14) | (1 << 13) | (0xf0007f64 & 0x3ff)
        addw = (2 << 30) | (9 << 25) | (0x00 << 19) | (8 << 14) | (1 << 13) | (0xf0007f64 & 0x3ff)
        nop = 0x01000000
        for second in (orw, addw):
            mem = {base: sethi, base + 4: nop, base + 8: second}
            hits = M.loose_sethi_hits(lambda a: mem.get(a, nop), base, base + 12, {0xf0007f64})
            self.assertEqual([h[2] for h in hits], [0xf0007f64])
        far = {base: sethi, base + 4 * (M.HORIZON + 1): orw}          # beyond the horizon
        self.assertEqual(M.loose_sethi_hits(lambda a: far.get(a, nop), base, base + 4 * (M.HORIZON + 2), {0xf0007f64}), [])
        g0 = {base: (4 << 22) | (0xf0007f64 >> 10), base + 4: orw}    # rd = g0 is a nop/no register
        self.assertEqual(M.loose_sethi_hits(lambda a: g0.get(a, nop), base, base + 8, {0xf0007f64}), [])

    def test_prefix(self):
        sysmem = b'\x00' * 8 + b'TAIL' + b'BBBB'
        rd = lambda a, n: sysmem[a - 0x100:a - 0x100 + n]
        self.assertFalse(M.prefix_differs(b'TAIL', rd, 0x10c, 0x100))   # countermodel: System's B is preceded by the tail
        self.assertTrue(M.prefix_differs(b'XXXX', rd, 0x10c, 0x100))
        self.assertFalse(M.prefix_differs(b'X' * 16, rd, 0x10c, 0x100)) # cannot compare: not accepted


if __name__ == '__main__':
    unittest.main()
