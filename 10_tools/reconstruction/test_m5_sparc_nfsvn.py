#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_nfsvn.py (plan 853)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_nfsvn as N
import m5_sparc_minimon as MM


class T(unittest.TestCase):
    def test_apply_changes(self):
        v = {'a': 'NOT_MATCH', 'b': 'NOT_MATCH', 'c': 'OBJECT_MATCH'}
        c848, c850 = {'a': ['NOT_MATCH', 'OBJECT_MATCH']}, {'b': ['NOT_MATCH', 'OBJECT_MATCH']}
        w = N.apply_changes(v, [c848, c850])
        self.assertEqual(w, {'a': 'OBJECT_MATCH', 'b': 'OBJECT_MATCH', 'c': 'OBJECT_MATCH'})
        self.assertEqual(v['a'], 'NOT_MATCH')                                   # the input is not changed
        with self.assertRaises(AssertionError):                                 # a change applied twice
            N.apply_changes(v, [c848, c848])
        with self.assertRaises(KeyError):                                       # an unknown object
            N.apply_changes(v, [{'z': ['NOT_MATCH', 'OBJECT_MATCH']}])
        cbi, res = {'d'}, set()
        v2 = dict(v, d='NOT_MATCH')
        self.assertNotEqual(MM.tally(N.apply_changes(v2, [c848]), cbi, res), MM.tally(N.apply_changes(v2, [c848, c850]), cbi, res))

    def test_candidates(self):
        zf = [dict(object='x.o', candidate=[0x10, 0x20]), dict(object='y.o', candidate=[0x28, 0x30]), dict(object='z.o')]
        mm = dict(classification='CODE+BSS_INFERRED', bss=dict(candidate=['0x40', '0x50']))
        c = N.candidates(zf, mm, 'm.o')
        self.assertEqual(c, [(0x10, 0x20, 'x.o'), (0x28, 0x30, 'y.o'), (0x40, 0x50, 'm.o')])
        self.assertEqual(MM.overlaps((0x20, 0x28), c), [])                     # touching both neighbours
        self.assertEqual(MM.overlaps((0x44, 0x48), c), ['m.o'])                # overlapping miniMon only
        self.assertEqual(MM.overlaps((0x1f, 0x29), c), ['x.o', 'y.o'])
        with self.assertRaises(AssertionError):
            N.candidates(zf, dict(mm, classification=None), 'm.o')
        with self.assertRaises(AssertionError):
            N.candidates(zf, mm, 'x.o')
        with self.assertRaises(AssertionError):
            N.candidates(zf, dict(mm, bss=dict(candidate=['0x50', '0x40'])), 'm.o')


if __name__ == '__main__':
    unittest.main()
