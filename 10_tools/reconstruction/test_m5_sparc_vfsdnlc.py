#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_vfsdnlc.py (plan 873)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_vfsdnlc as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.m = open(os.path.join(here, U.MAIN), encoding='latin1').read()
        self.k = open(os.path.join(here, U.M68K), encoding='latin1').read()
        self.L = self.m.split('\n')

    def test_edit(self):
        t = U.edit(self.m, self.k)
        n = t.split('\n')
        self.assertEqual(len(n) - 1, 522)
        self.assertEqual(U.unedit(t), self.m)
        self.assertEqual([i + 1 for i, l in enumerate(n) if 'plan 873' in l], [55, 57, 59, 75, 77, 79, 90, 92, 94, 104, 106, 108])
        for k in (55, 75, 90, 104):                              # each group: #if sparc, static inline, #else, static, #endif, then the helper
            self.assertEqual(n[k - 1:k + 5][:5], list(U.SPARC_MARK[:1]) + ['static inline', U.SPARC_MARK[1], 'static', U.SPARC_MARK[2]])
        self.assertEqual([n[k + 4] for k in (55, 75, 90, 104)], list(U.HELPERS.values()))
        # the SPARC text is the m68k overlay with only the marker lines changed
        km = self.k.split('\n')
        self.assertEqual(len(km), len(n))
        self.assertEqual([i + 1 for i in range(len(n)) if n[i] != km[i]], [55, 57, 59, 75, 77, 79, 90, 92, 94, 104, 106, 108])
        self.assertNotIn('m68k', t)
        self.assertNotEqual('\n'.join(l for l in n if 'plan 873' not in l), self.m)   # markers alone are not the inverse

    def test_rejects(self):
        L = self.L
        for bad in ('\n'.join(L[:70] + ['static int'] + L[71:]),          # an anchor changed
                    '\n'.join(L[:55] + ['zinsque2(ncp2, ncp1)'] + L[56:]),  # a helper name changed
                    '\n'.join(L[:10] + ['/* m68k */'] + L[11:]),           # an arch word present
                    self.m + '\n'):                                         # one more line
            with self.assertRaises(AssertionError):
                U.edit(bad, self.k)
        with self.assertRaises(AssertionError):                             # the m68k overlay changed
            U.edit(self.m, self.k.replace('static inline', 'static __inline__', 1))
        t = U.edit(self.m, self.k).split('\n')
        with self.assertRaises(AssertionError):                             # a stray #endif
            U.unedit('\n'.join(t + [U.SPARC_MARK[2]]))
        with self.assertRaises(AssertionError):                             # a marker text changed
            U.unedit('\n'.join([l + ' x' if l == U.SPARC_MARK[1] else l for l in t]))

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 300), ('_b', 'SECT', '__text', True, 900)] + [(g, 'SECT', '__text', False, 4 * i) for i, g in enumerate(U.GONE_LOCAL)] \
            + [('_dnlc_rm', 'SECT', '__text', False, 1856), ('_dnlc_search', 'SECT', '__text', False, 2012), ('_v', 'SECT', '__data', True, 0),
               ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        good = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 168), ('_dnlc_rm', 'SECT', '__text', False, 1860),
                ('_dnlc_search', 'SECT', '__text', False, 2060), ('_v', 'SECT', '__data', True, 0), ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(1, ('_b', 'SECT', '__text', False, 168)),                    # external made local
                good + [('_a', 'SECT', '__text', True, 0)],                       # duplicate
                good + [('_insque2', 'SECT', '__text', False, 0)],                # a helper left
                rep(2, ('_dnlc_rmx', 'SECT', '__text', False, 1860)),             # local name changed
                rep(2, ('_dnlc_rm', 'SECT', '__text', False, 2060))[:3] + [('_dnlc_search', 'SECT', '__text', False, 1860)] + good[4:],   # swapped places
                rep(2, ('_dnlc_rm', 'SECT', '__text', True, 1860)),               # local made external
                rep(4, ('_v', 'SECT', '__data', True, 4)),                        # data offset
                rep(5, ('_c', 'COMMON', None, True, 4)),                          # COMMON size
                good + [('_y', 'UNDF', None, True, 0)],                           # another undefined
                rep(6, ('_x', 'UNDF', None, False, 0)),                           # undefined binding
                good + [('_z', 'SECT', '__bss', True, 0)]]                        # another section
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_changes_874(self):                                  # plan 874: plans 848 ... 872 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_874()
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o'],
                                                   ['V815__L2_158__ufs_vnodeops.o'], ['V815__L2_308__ufs_dir.o'], ['V815__L2_156__ufs_inode.o'],
                                                   ['V815__L2_155__ufs_alloc.o'], ['V815__L2_157__ufs_vfsops.o'], ['V815__L2_306__tcp_input.o'],
                                                   ['V815__L2_171__init_main.o'], ['V815__L2_172__kern_clock.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:10]))          # plan 872 left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[10:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')

    def test_manifest_entry(self):
        import tempfile, shutil
        d = tempfile.mkdtemp(dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scratch'))
        try:
            with open(os.path.join(d, 'output.manifest'), 'w') as f:
                f.write('ab 3 stage/x.o\n')
            self.assertEqual(U.manifest_entry(d, 'stage/x.o'), ('ab', 3))
            self.assertIsNone(U.manifest_entry(d, 'stage/y.o'))
            self.assertNotEqual(U.manifest_entry(d, 'stage/x.o'), ('ac', 3))
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
