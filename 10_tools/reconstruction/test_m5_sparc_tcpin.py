#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_tcpin.py (plan 866)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_tcpin as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, U.MAIN), encoding='latin1') as f:
            self.src = f.read()
        self.L = self.src.split('\n')

    def test_edit(self):
        t = U.edit(self.src)
        n = t.split('\n')
        self.assertEqual(len(n) - 1, 1516)
        self.assertEqual(U.unedit(t), self.src)
        self.assertEqual(n[:301], self.L[:301])                      # lines before the group unchanged
        self.assertEqual(n[301:312], [U.IF] + U.ARM + [U.ELSE] + self.L[301:305] + [U.ENDIF])
        self.assertEqual(n[312:], self.L[305:])                      # lines after the group unchanged
        self.assertEqual([l for l in n if 'plan 866' in l], [U.IF, U.ELSE, U.ENDIF])
        # deleting the three markers alone does not give the 07 file back (plan 866.5)
        self.assertNotEqual('\n'.join(l for l in n if 'plan 866' not in l), self.src)

    def test_rejects(self):
        L = self.L
        for bad in ('\n'.join(L[:303] + ['\tNTOHL(ti->ti_akk);'] + L[304:]),          # anchor changed
                    '\n'.join(L[:250] + L[251:301] + [''] + L[301:]),               # group moved by one line
                    '\n'.join(L[:10] + ['/* plan 866 */'] + L[11:]),                # tag outside the markers
                    '\n'.join(L[:10] + ['#if sparc'] + L[11:]),                     # sparc already present
                    '\n'.join(L[:9] + ['\tNTOHS(x);'] + L[10:])):                   # one more NTOH line
            with self.assertRaises(AssertionError):
                U.edit(bad)
        t = U.edit(self.src).split('\n')
        for bad in (t[:303] + ['\tti->ti_ack = ntohl(ti->ti_akk);'] + t[304:],     # SPARC arm changed
                    t[:311] + t[312:],                                              # #endif missing
                    t + [U.ELSE]):                                                   # marker duplicated
            with self.assertRaises((AssertionError, ValueError)):
                U.unedit('\n'.join(bad))

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 8), ('_v', 'SECT', '__data', True, 0), ('_w', 'SECT', '__data', True, 4),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0), ('.udiv', 'UNDF', None, True, 0)]
        good = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 12), ('_v', 'SECT', '__data', True, 0), ('_w', 'SECT', '__data', True, 4),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0), ('.udiv', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(1, ('_b', 'SECT', '__text', False, 12)),                     # text binding changed
                good + [('_a', 'SECT', '__text', True, 0)],                       # duplicate
                rep(3, ('_w', 'SECT', '__data', True, 8)),                        # external data offset
                rep(3, ('_w', 'SECT', '__data', False, 4)),                       # data made local
                good + [('_l.3', 'SECT', '__data', False, 12)],                   # new local data
                rep(4, ('_c', 'COMMON', None, True, 4)),                          # COMMON size
                rep(5, ('_x', 'UNDF', None, False, 0)),                           # undefined binding changed (plan 866.5)
                good + [('_y', 'UNDF', None, True, 0)], good[:6],                 # undefined more / less
                good + [('_z', 'SECT', '__bss', True, 0)]]
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_changes_867(self):                                  # plan 867: plans 848 ... 865 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_867()
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o'],
                                                   ['V815__L2_158__ufs_vnodeops.o'], ['V815__L2_308__ufs_dir.o'], ['V815__L2_156__ufs_inode.o'],
                                                   ['V815__L2_155__ufs_alloc.o'], ['V815__L2_157__ufs_vfsops.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:7]))          # plan 865 left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[7:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')

    def test_manifest_entry(self):
        import tempfile, shutil
        d = tempfile.mkdtemp(dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scratch'))
        try:
            with open(os.path.join(d, 'output.manifest'), 'w') as f:
                f.write('ab 3 stage/x.o\n')
            self.assertEqual(U.manifest_entry(d, 'stage/x.o'), ('ab', 3))
            self.assertIsNone(U.manifest_entry(d, 'stage/y.o'))
            self.assertNotEqual(U.manifest_entry(d, 'stage/x.o'), ('ac', 3))   # another SHA: output_manifest_ok false
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
