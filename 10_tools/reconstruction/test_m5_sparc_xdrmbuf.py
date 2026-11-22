#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_xdrmbuf.py (plan 879)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_xdrmbuf as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.m = open(os.path.join(here, U.MAIN), encoding='latin1').read()
        self.L = self.m.split('\n')

    def test_edit(self):
        t = U.edit(self.m)
        n = t.split('\n')
        self.assertEqual(len(n) - 1, 309)
        self.assertEqual(U.unedit(t), self.m)
        self.assertEqual([i + 1 for i, l in enumerate(n) if 'plan 879' in l], [95, 96, 97, 98, 125, 126, 127, 128, 302, 303])
        self.assertEqual(n[94:98], U.GETL_NEW)
        self.assertEqual(n[124:128], U.PUTL_NEW)
        self.assertEqual(n[300:303], [self.L[294]] + U.INL_NEW)
        self.assertEqual(n[:94], self.L[:94])
        self.assertEqual(n[98:124], self.L[95:121])
        self.assertEqual(n[128:301], self.L[122:295])
        self.assertEqual(n[303:], self.L[295:])
        self.assertEqual([l.replace(U.M, '') for l in n if 'plan 879' in l][3], '\t' + U.GETL)   # the 07 line re-indented, text kept
        self.assertNotEqual('\n'.join(l for l in n if 'plan 879' not in l), self.m)

    def test_rejects(self):
        L = self.L
        for bad in ('\n'.join(L[:94] + ['\t*lp = ntohl(*((long *)xdrs->x_private));'] + L[95:]),   # getlong anchor changed
                    '\n'.join(L[:121] + ['\t*(long *)xdrs->x_private = htonl( *lp);'] + L[122:]),   # putlong anchor changed
                    '\n'.join(L[:294] + ['\tif (xdrs->x_handy > len) {'] + L[295:]),               # inline anchor changed
                    '\n'.join(L[:10] + ['/* sparc */'] + L[11:]),                                 # an arch word present
                    '\n'.join(L[:10] + ['/* plan 879 */'] + L[11:]),                              # a plan 879 text present
                    self.m + '\n'):                                                               # one more line
            with self.assertRaises(AssertionError):
                U.edit(bad)
        t = U.edit(self.m).split('\n')
        J = '\n'.join
        with self.assertRaises(AssertionError):                                                  # a marker text changed
            U.unedit(J([l.replace('plan 879 (SPARC)', 'plan 879 (SPARC) x') if k == 96 else l for k, l in enumerate(t)]))
        with self.assertRaises(AssertionError):                                                  # a marked line removed
            U.unedit(J(t[:96] + t[97:]))
        with self.assertRaises(AssertionError):                                                  # an unmarked group line changed: the 07 line kept
            U.unedit(J(t[:300] + ['\tif (xdrs->x_handy > len) {'] + t[301:]))
        with self.assertRaises(AssertionError):                                                  # a group twice
            U.unedit(J(t[:98] + t[94:98] + t[98:]))
        with self.assertRaises(AssertionError):                                                  # the two long groups exchanged
            U.unedit(J(t[:94] + t[124:128] + t[98:124] + t[94:98] + t[128:]))
        with self.assertRaises(AssertionError):                                                  # an extra marked line
            U.unedit(J(t[:10] + ['/* plan 879 (SPARC) */'] + t[10:]))

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 900), ('_v', 'SECT', '__data', True, 0),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        good = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 996), ('_v', 'SECT', '__data', True, 0),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(1, ('_b', 'SECT', '__text', False, 996)),                 # text binding changed
                good + [('_a', 'SECT', '__text', True, 0)],                    # duplicate
                good + [('_l', 'SECT', '__text', False, 40)],                  # a local symbol
                rep(2, ('_v', 'SECT', '__data', True, 4)),                     # data offset
                rep(3, ('_c', 'COMMON', None, True, 4)),                       # COMMON size
                good + [('_y', 'UNDF', None, True, 0)],                        # another undefined
                good[:4],                                                      # an undefined missing
                rep(4, ('_x', 'UNDF', None, False, 0)),                        # undefined binding
                good + [('_z', 'SECT', '__bss', True, 0)]]                     # another section
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_changes_880(self):                                  # plan 880: plans 848 ... 876 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_880()
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o'],
                                                   ['V815__L2_158__ufs_vnodeops.o'], ['V815__L2_308__ufs_dir.o'], ['V815__L2_156__ufs_inode.o'],
                                                   ['V815__L2_155__ufs_alloc.o'], ['V815__L2_157__ufs_vfsops.o'], ['V815__L2_306__tcp_input.o'],
                                                   ['V815__L2_171__init_main.o'], ['V815__L2_172__kern_clock.o'], ['V815__L2_130__vfs_dnlc.o'],
                                                   ['V815__L2_067__vm_resident.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:12]))          # plan 876 left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[12:])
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
