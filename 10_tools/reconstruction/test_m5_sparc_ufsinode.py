#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_ufsinode.py (plan 860), the edits on the 07 file."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_ufsinode as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, '07_kernel', U.SRC), encoding='latin1') as f:
            self.src = f.read()
        with open(os.path.join(here, '07_kernel/v183.34/m68k', U.SRC), encoding='latin1') as f:
            self.m68k = f.read().split('\n')
        self.L = self.src.split('\n')

    def test_i01_is_the_m68k_form(self):
        n = U.edit(self.src, 'i01').split('\n')
        self.assertEqual(len(n) - 1, 1178)
        diff = [i for i in range(len(n)) if n[i] != self.m68k[i]]
        self.assertEqual([i + 1 for i in diff], [471, 472, 473, 475, 650, 651, 652, 654])        # only the marker lines differ
        for i in diff:
            self.assertEqual(self.m68k[i].replace('m68k', 'sparc').replace('plan 449 (sparc)', 'plan 860 (SPARC)').replace('_bcopy', '_memcpy'), n[i])

    def test_line_map(self):
        L = self.L
        for v, nl, at1045 in (('i01', 1178, 1053), ('i02', 1183, 1058)):
            n = U.edit(self.src, v).split('\n')
            f = U.line_map(v)
            self.assertEqual(len(n) - 1, nl)
            for i in range(len(n)):
                o = f(i + 1)
                if o is None:
                    self.assertIn('plan 860 (SPARC)', n[i])
                else:
                    self.assertEqual(n[i], L[o - 1], (v, i + 1))
            self.assertEqual((f(474), f(653), f(at1045)), (471, 646, 1045))
        self.assertEqual(U.map_stderr('a/ufs_inode.c:1053: w\nb/ufs_inode.c:160: w', 'i01'), 'a/ufs_inode.c:1045: w\nb/ufs_inode.c:160: w')
        with self.assertRaises(AssertionError):
            U.map_stderr('ufs_inode.c:472: w', 'i01')                  # an inserted line

    def test_i02(self):
        n = U.edit(self.src, 'i02').split('\n')
        self.assertEqual(n[660:667], [U.IF_UID, '\t\t\t dp->di_uid = ip->i_ruid;' + U.M, '\t\t\t dp->di_gid = ip->i_rgid;' + U.M, U.ELSE, U.L653, U.L654, U.ENDIF])
        self.assertEqual(sum('plan 860 (SPARC)' in l for l in n), 13)

    def test_rejects(self):
        L = self.L
        with self.assertRaises(AssertionError):
            U.edit('\n'.join(L[:400] + L[401:]), 'i01')
        with self.assertRaises(AssertionError):
            U.edit(self.src.replace(U.L654, U.L654 + ' '), 'i02')
        with self.assertRaises(AssertionError):
            U.edit(self.src, 'i03')

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 100), ('_d', 'SECT', '__data', True, 4),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)] + [(n, 'UNDF', None, True, 0) for n in U.GONE_UNDEF]
        good = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 108), ('_d', 'SECT', '__data', True, 4),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])                 # a text offset may move
        bads = [good + [('_e', 'SECT', '__text', True, 0)], good[1:], good + [('_a', 'SECT', '__text', True, 0)],
                [('_a', 'SECT', '__text', False, 0)] + good[1:], good[:2] + [('_d', 'SECT', '__data', True, 8)] + good[3:],
                good[:3] + [('_c', 'COMMON', None, True, 4)] + good[4:], good + [('_y', 'UNDF', None, True, 0)], good[:4],
                good + [('_z', 'SECT', '__bss', True, 0)], good + [('_byte_swap_inode_in', 'UNDF', None, True, 0)]]
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_changes_861(self):                                  # plan 861: plans 848, 850, 855, 857, 859 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_861()
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o'],
                                                   ['V815__L2_158__ufs_vnodeops.o'], ['V815__L2_308__ufs_dir.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:4]))          # plan 859 left out
        with self.assertRaises(AssertionError):                           # plan 859 applied twice
            N.apply_changes(v, ch + ch[4:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')

    def test_manifest_entry(self):
        import tempfile, shutil
        d = tempfile.mkdtemp(dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scratch'))
        try:
            with open(os.path.join(d, 'output.manifest'), 'w') as f:
                f.write('ab 3 stage/x.o\ncd 0 stage/_log/00.err\n')
            self.assertEqual(U.manifest_entry(d, 'stage/x.o'), ('ab', 3))
            self.assertIsNone(U.manifest_entry(d, 'stage/y.o'))
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
