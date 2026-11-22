#!/usr/bin/env python3
"""synthetic test of the edit of m5_sparc_nfspagein.py (plan 851), on the 07 file."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_nfspagein as N


class T(unittest.TestCase):
    def test_edit(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        src = open(os.path.join(here, '07_kernel', N.SRC), encoding='latin1').read()
        L = src.split('\n')
        n1 = N.edit(src, 'n01').split('\n')
        self.assertEqual(n1[:2226], L[:2226])                          # nothing before line 2227 changes
        self.assertEqual(n1[2226 + 1 + 21:], L[2284:])                  # nothing after line 2284 changes (marker + 21 body lines)
        body = n1[2227:2248]
        self.assertEqual([l for l in body if l.strip()], [l[1:] for l in L[2262:2283] if l.strip()])   # the body, one tab less
        self.assertFalse(any(('breadDirect' in l or 'incore' in l or 'vnReadAhead' in l) and 'plan 851' not in l for l in n1[2100:2330]))   # the marker comment names it
        n2 = N.edit(src, 'n02').split('\n')
        self.assertEqual(sum('incore(' in l for l in n2), sum('incore(' in l for l in n1) + 1)   # the file has incore( elsewhere too
        self.assertEqual(len(n2), len(n1) + 5)
        n3 = N.edit(src, 'n03').split('\n')
        self.assertEqual(n3[485], N.RW_NEW)
        self.assertEqual(n3[:485] + n3[486:], n1[:485] + n1[486:])
        with self.assertRaises(AssertionError):
            N.edit('\n'.join(L[:2226] + L[2227:]), 'n01')


if __name__ == '__main__':
    unittest.main()
