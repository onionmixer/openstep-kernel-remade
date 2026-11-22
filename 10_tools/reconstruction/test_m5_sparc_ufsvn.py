#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_ufsvn.py (plan 856), the edits on the 07 file."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_ufsvn as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.src = open(os.path.join(here, '07_kernel', U.SRC), encoding='latin1').read()
        self.L = self.src.split('\n')

    def test_u01(self):
        L, n = self.L, U.edit(self.src, 'u01').split('\n')
        self.assertEqual(len(n) - 1, 1813)
        self.assertEqual(n[:398], L[:398])
        self.assertEqual(n[398:407], [U.GUARD, U.IF_IN, U.SW_IN, U.ENDG, U.UIO, U.GUARD, U.IF_OUT, U.SW_OUT, U.ENDG])
        self.assertEqual(n[407:], L[403:])
        self.assertEqual(sum('plan 856 (SPARC)' in l for l in n), 4)

    def test_u02(self):
        L, n = self.L, U.edit(self.src, 'u02').split('\n')
        self.assertEqual(len(n) - 1, 1788)
        self.assertEqual(n[:398], L[:398])
        self.assertEqual(n[407:1643], L[403:1639])                         # up to line 1639 of the 07 file
        self.assertEqual(n[1643], U.NOTE)
        self.assertEqual(n[1644:1669], [l[1:] if l.startswith('\t') else l for l in L[1664:1689]])
        self.assertEqual(n[1669:], L[1690:])                               # from line 1691 of the 07 file
        self.assertFalse(any('breadDirect' in l and 'plan 856' not in l for l in n))
        self.assertEqual(sum('byte_swap' in l for l in n), 2)

    def test_rejects(self):
        L = self.L
        with self.assertRaises(AssertionError):
            U.edit('\n'.join(L[:390] + L[391:]), 'u01')                   # rwip lines moved
        with self.assertRaises(AssertionError):
            U.edit('\n'.join(L[:1600] + L[1601:]), 'u02')                 # pagein lines moved
        with self.assertRaises(AssertionError):
            U.edit(self.src + '\n/* breadDirect */', 'u02')               # a name outside the range
        with self.assertRaises(AssertionError):
            U.edit(self.src, 'u03')

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text'), ('_d', 'SECT', '__data'), ('_c', 'COMMON', None), ('_x', 'UNDF', None)] + \
               [(n, 'UNDF', None) for n in U.UNDEF_GONE['u02']]
        good = [('_a', 'SECT', '__text'), ('_d', 'SECT', '__data'), ('_c', 'COMMON', None), ('_x', 'UNDF', None)]
        self.assertTrue(U.symbol_gate(ctrl, good, 'u02')['ok'])
        self.assertTrue(U.symbol_gate(ctrl, good + [('_breadDirect', 'UNDF', None)], 'u01')['ok'])
        self.assertFalse(U.symbol_gate(ctrl, good, 'u01')['ok'])
        for bad in (good + [('_b', 'SECT', '__text')], good[1:], good[:2] + good[3:], good + [('_y', 'UNDF', None)],
                    good[:3], good + [('_z', 'INDR', None)], [('_a', 'SECT', '__data')] + good[1:]):
            self.assertFalse(U.symbol_gate(ctrl, bad, 'u02')['ok'], bad)

    def test_changes_857(self):                                  # plan 857: plans 848, 850, 855 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_857()
        self.assertEqual(len(ch), 3)
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:2]))          # plan 855 left out
        with self.assertRaises(AssertionError):                           # plan 855 applied twice
            N.apply_changes(v, ch + ch[2:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')


if __name__ == '__main__':
    unittest.main()
