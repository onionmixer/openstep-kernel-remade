#!/usr/bin/env python3
"""synthetic tests of the pure parts of zerofill_sparc.py (plan 825)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zerofill_sparc as Z

M = 1 << 32


def hi(addr):
    return (addr >> 10) & 0x3fffff


class Solve(unittest.TestCase):
    def test_unique(self):
        V, target = 0x10, 0xf012f55c                     # object value 0x10 linked at 0xf012f55c
        d = (target - V) % M
        self.assertEqual(Z.solve([(hi(target), V)], [(target & 0x3ff, V)]), (d, 'unique'))
        self.assertEqual(Z.place(0x0, d) + V, target)

    def test_needs_both(self):
        self.assertEqual(Z.solve([], [(1, 0)])[0], None)
        self.assertEqual(Z.solve([(1, 0)], [])[0], None)

    def test_residues_differ(self):
        self.assertEqual(Z.solve([(hi(0x4000), 0)], [(0x0, 0), (0x4, 0)]), (None, 'LO10 residues differ'))

    def test_intervals_do_not_meet(self):
        self.assertEqual(Z.solve([(hi(0x4000), 0), (hi(0x8000), 0)], [(0, 0)])[0], None)

    def test_wrapping_interval(self):
        # V larger than the linked HI22 base: the interval crosses zero
        iv = Z.hi_intervals(0, 0x200)
        self.assertEqual(iv, [(M - 0x200, M), (0, 0x200)])
        self.assertEqual(Z.solve([(0, 0x200)], [(0x100, 0x200)]), ((0x100 - 0x200) % M, 'unique'))

    def test_high_address_normalization(self):
        self.assertEqual(Z.place(0x420, (0xf012f55c - 0x420) % M), 0xf012f55c)      # never negative

    def test_range_d025(self):
        r = dict(scattered=False, V=0x1c, r_value=None)
        self.assertTrue(Z.target_in_range(r, 0x10, 0x10))
        self.assertFalse(Z.target_in_range(dict(r, V=0x20), 0x10, 0x10))
        s = dict(scattered=True, V=0x0c, r_value=0x10)                 # addend -4: r_value is checked (D025)
        self.assertTrue(Z.target_in_range(s, 0x10, 0x10))

    def test_conclusion_and_split_single(self):                 # D188
        recs = [dict(type='HI22', scattered=False, pcrel=False), dict(type='LO10', scattered=False, pcrel=False)]
        self.assertEqual(Z.conclude(True, True), 'reference-inferred')
        self.assertEqual(Z.conclude(True, False), 'fail')
        self.assertEqual(Z.conclude(True, False, True), 'reference-inferred-single')
        self.assertEqual(Z.conclude(False, False, True), 'fail')                  # a failed check is never single
        self.assertEqual(Z.conclude(True, True, True), 'reference-inferred')      # detected wins
        self.assertTrue(Z.split_single(True, False, recs))
        self.assertFalse(Z.split_single(True, True, recs))                        # negative detected
        self.assertFalse(Z.split_single(True, False, recs + [dict(type='LO10', scattered=False, pcrel=False)]))
        self.assertFalse(Z.split_single(True, False, recs[:1]))                   # missing LO10
        self.assertFalse(Z.split_single(True, False, [dict(recs[0], scattered=True), recs[1]]))
        self.assertFalse(Z.split_single(True, False, [recs[0], dict(recs[1], pcrel=True)]))
        self.assertFalse(Z.split_single(True, False, [dict(type='HI22', scattered=False), recs[1]]))   # pcrel unknown
        self.assertFalse(Z.split_single(False, False, recs))


if __name__ == '__main__':
    unittest.main()
