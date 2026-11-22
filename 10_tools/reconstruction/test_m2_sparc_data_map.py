#!/usr/bin/env python3
"""Synthetic tests of plan 800 run building and range validation (plan 800.2 step 4)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_data_map as M

A, B, C = 'A', 'B', 'C'


def runs(*anchors):
    return M.build_runs([(a, o, 'ext', []) for a, o in anchors])


class Map(unittest.TestCase):
    def test_build(self):
        r = runs((0, A), (4, A), (8, B), (12, A))
        self.assertEqual([x['owner'] for x in r], [A, B, A])

    def test_pass_and_sides(self):
        v = M.validate_range(runs((0, A), (16, B), (20, B), (40, C)), 16, 32, B)
        self.assertTrue(v['passed'])
        self.assertEqual(v['iv'], {'start': True, 'end': True})

    def test_no_own_anchor_untested(self):
        v = M.validate_range(runs((0, A), (40, C)), 16, 32, B)
        self.assertEqual((v['iii'], v['iv'], v['passed']), ('untested', 'untested', True))

    def test_foreign_inside(self):
        v = M.validate_range(runs((16, B), (20, C), (24, B)), 16, 32, B)
        self.assertFalse(v['i'])
        self.assertFalse(v['passed'])

    def test_split_and_outside(self):
        v = M.validate_range(runs((16, B), (40, C), (48, B)), 16, 32, B)
        self.assertFalse(v['ii'])
        self.assertFalse(v['iii'])
        self.assertFalse(v['passed'])

    def test_wrong_side(self):
        v = M.validate_range(runs((0, A), (12, B), (40, C)), 16, 32, B)   # own first anchor before the real start
        self.assertFalse(v['ii'])
        v = M.validate_range(runs((0, A), (16, B), (28, C)), 16, 32, B)   # next run starts before the real end
        self.assertFalse(v['i'])

    def test_section_edges(self):
        v = M.validate_range(runs((16, B), (40, C)), 16, 32, B)           # no preceding run: start side untested
        self.assertEqual(v['iv'], {'end': True})
        self.assertTrue(v['passed'])


if __name__ == '__main__':
    unittest.main()
