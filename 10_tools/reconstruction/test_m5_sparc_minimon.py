#!/usr/bin/env python3
"""synthetic tests of m5_sparc_minimon.py (plan 846)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_minimon as M


class T(unittest.TestCase):
    def test_overlaps(self):
        others = [(0, 10, 'a'), (20, 30, 'b'), (40, 50, 'c')]
        self.assertEqual(M.overlaps((10, 20), others), [])            # touching both ends
        self.assertEqual(M.overlaps((5, 15), others), ['a'])          # partial
        self.assertEqual(M.overlaps((21, 29), others), ['b'])         # contained
        self.assertEqual(M.overlaps((15, 45), others), ['b', 'c'])    # containing one, partial another

    def test_tally(self):
        v = {'o1': 'OBJECT_MATCH', 'o2': 'NOT_MATCH', 'o3': 'NOT_MATCH', 'o4': 'NOT_MATCH'}
        self.assertEqual(M.tally(v, {'o2'}, {'o3'}), dict(OBJECT_MATCH=1, CODE_BSS_INFERRED=1, L1_RESOLVED_MATCH=1, remaining=1, total=4))
        with self.assertRaises(AssertionError):
            M.tally(v, {'o1'}, set())                                  # an OBJECT_MATCH cannot also be CODE+BSS_INFERRED
        with self.assertRaises(AssertionError):
            M.tally(v, {'o2'}, {'o2'})                                 # the two sets are disjoint
        with self.assertRaises(AssertionError):
            M.tally(v, {'x'}, set())                                   # unknown object


if __name__ == '__main__':
    unittest.main()
