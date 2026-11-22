#!/usr/bin/env python3
"""Synthetic tests of the plan 803 consolidation rules (plan 803.2 step 5)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_objects as M

T0, T1 = 0x1000, 0x2000
# boundary 0/1 decided with a static head (B's first seed 0x1400, boundary 0x13f0); boundary 1/2 undecided [0x1800, 0x1900]
BND = [(0x13f0, 0x13f0, True), (0x1800, 0x1900, False)]


class Ends(unittest.TestCase):
    def test_rows(self):
        e = M.row_ends(BND, T0, T1)
        self.assertEqual(e[0], ((T0, T0, True), (0x13f0, 0x13f0, True)))
        self.assertEqual(e[1], ((0x13f0, 0x13f0, True), (0x1800, 0x1900, False)))
        self.assertEqual(e[2], ((0x1800, 0x1900, False), (T1, T1, True)))

    def test_rejects_inconsistent(self):
        with self.assertRaises(AssertionError):
            M.row_ends([(0x1400, 0x1500, True)], T0, T1)        # decided but wide
        with self.assertRaises(AssertionError):
            M.row_ends([(0x1400, 0x1400, False)], T0, T1)       # undecided but a point
        with self.assertRaises(AssertionError):
            M.row_ends([(0x1400, 0x1400, True), (0x1300, 0x1300, True)], T0, T1)   # not ordered


class Entries(unittest.TestCase):
    E = M.row_ends(BND, T0, T1)

    def test_place(self):
        self.assertEqual(M.place_entry(T0, self.E), ('row', 0))
        self.assertEqual(M.place_entry(0x13f0, self.E), ('row', 1))       # the static head belongs to B
        self.assertEqual(M.place_entry(0x17fc, self.E), ('row', 1))
        self.assertEqual(M.place_entry(0x1800, self.E), ('window', 1))    # window lower is inside the window
        self.assertEqual(M.place_entry(0x18fc, self.E), ('window', 1))
        self.assertEqual(M.place_entry(0x1900, self.E), ('row', 2))       # window upper is B's
        self.assertIsNone(M.place_entry(0x0ffc, self.E))


class Data(unittest.TestCase):
    TEXT = {'a.c': [3], 'b.c|m.c': [5], 's.c': [7, 9]}

    def test_link(self):
        self.assertEqual(M.link_owner('a.c', self.TEXT), ('row', [3]))
        self.assertEqual(M.link_owner('s.c', self.TEXT), ('rows', [7, 9]))
        self.assertEqual(M.link_owner('unmapped#461', self.TEXT), ('row', [461]))
        self.assertEqual(M.link_owner('b.c|m.c', self.TEXT), ('row', [5]))      # composite keys match whole
        self.assertEqual(M.link_owner('b.c', self.TEXT), ('none', []))          # a constituent is only a diagnostic


if __name__ == '__main__':
    unittest.main()
