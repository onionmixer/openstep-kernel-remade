#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_ufsvfsops.py (plan 864)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_ufsvfsops as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, U.MAIN), encoding='latin1') as f:
            self.src = f.read()
        with open(os.path.join(here, '07_kernel/v183.34/m68k', U.SRC), encoding='latin1') as f:
            self.m68k = f.read().split('\n')
        self.L = self.src.split('\n')

    def test_edit(self):
        n = U.edit(self.src).split('\n')
        self.assertEqual(len(n) - 1, 805)
        self.assertEqual([l for l in n if 'plan 864 (SPARC)' not in l], self.L)
        self.assertEqual(sum(l == U.GUARD for l in n), 7)
        self.assertEqual(sum(l == U.ENDG for l in n), 7)
        # the same groups as the m68k overlay's #ifndef m68k pairs
        m = self.m68k
        pairs, i = [], 0
        while i < len(m):
            if m[i].startswith('#ifndef\tm68k'):
                j = next(k for k in range(i, len(m)) if m[k].startswith('#endif') and 'plan 450 (m68k)' in m[k])
                pairs.append(m[i + 1:j])
                i = j
            i += 1
        ours, i = [], 0
        while i < len(n):
            if n[i] == U.GUARD:
                j = n.index(U.ENDG, i)
                ours.append(n[i + 1:j])
                i = j
            i += 1
        self.assertEqual(pairs, ours)

    def test_rejects(self):
        with self.assertRaises(AssertionError):
            U.edit('\n'.join(self.L[:200] + self.L[201:]))
        with self.assertRaises(AssertionError):
            U.edit(self.src + '\nbyte_swap_x();')

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_s', 'SECT', '__text', False, 8), ('_v', 'SECT', '__data', True, 0), ('_m', 'SECT', '__data', True, 28),
                ('_ufsrootdone.24', 'SECT', '__data', False, 32), ('_initdone.27', 'SECT', '__data', False, 44), ('_c', 'COMMON', None, True, 8),
                ('_x', 'UNDF', None, True, 0)] + [(g, 'UNDF', None, True, 0) for g in U.GONE_UNDEF]
        good = [('_a', 'SECT', '__text', True, 0), ('_s', 'SECT', '__text', False, 4), ('_v', 'SECT', '__data', True, 0), ('_m', 'SECT', '__data', True, 28),
                ('_ufsrootdone.20', 'SECT', '__data', False, 32), ('_initdone.23', 'SECT', '__data', False, 44), ('_c', 'COMMON', None, True, 8),
                ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(1, ('_s', 'SECT', '__text', True, 4)),                       # text binding changed
                good + [('_a', 'SECT', '__text', True, 0)],                       # duplicate
                rep(4, ('_other.1', 'SECT', '__data', False, 32)),                # local, wrong name
                rep(5, ('_initdone.23', 'SECT', '__data', True, 44)),             # local made external
                rep(4, ('_ufsrootdone.20', 'SECT', '__data', False, 36)),         # local, another offset
                rep(4, ('_ufsrootdone.20', 'SECT', '__data', False, 44))[:5] + [('_initdone.23', 'SECT', '__data', False, 32)] + good[6:],   # swapped
                rep(3, ('_m', 'SECT', '__data', True, 24)),                       # external data offset
                rep(6, ('_c', 'COMMON', None, True, 4)),                          # COMMON size
                good + [('_y', 'UNDF', None, True, 0)], good[:7],                 # undefined more / less
                good + [('_z', 'SECT', '__bss', True, 0)], good + [('_byte_swap_ints', 'UNDF', None, True, 0)]]
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_changes_865(self):                                  # plan 865: plans 848 ... 863 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_865()
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o'],
                                                   ['V815__L2_158__ufs_vnodeops.o'], ['V815__L2_308__ufs_dir.o'], ['V815__L2_156__ufs_inode.o'],
                                                   ['V815__L2_155__ufs_alloc.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:6]))          # plan 863 left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[6:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')

    def test_manifest_entry(self):
        import tempfile, shutil
        d = tempfile.mkdtemp(dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scratch'))
        try:
            with open(os.path.join(d, 'output.manifest'), 'w') as f:
                f.write('ab 3 stage/x.o\n')
            self.assertEqual(U.manifest_entry(d, 'stage/x.o'), ('ab', 3))
            self.assertIsNone(U.manifest_entry(d, 'stage/y.o'))
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
