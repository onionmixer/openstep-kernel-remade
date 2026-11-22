#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_ufsdir.py (plan 858), the edit on the 07 file."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_ufsdir as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.src = open(os.path.join(here, '07_kernel', U.SRC), encoding='latin1').read()
        self.L = self.src.split('\n')

    def test_edit(self):
        L, n = self.L, U.edit(self.src).split('\n')
        self.assertEqual(len(n) - 1, 1638)
        self.assertEqual(n[:77], L[:77])
        self.assertEqual(n[77], U.INS_A[0])
        self.assertEqual(n[78:92], L[77:91])                            # the helper, inside the guard
        self.assertEqual(n[92:98], U.INS_B)
        self.assertEqual(n[98:], L[91:])
        self.assertEqual(sum('plan 858 (SPARC)' in l for l in n), 7)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        m68k = open(os.path.join(here, '07_kernel/v183.34/m68k', U.SRC), encoding='latin1').read().split('\n')
        self.assertEqual([i for i in range(len(m68k)) if m68k[i] != (L[:77] + ['x'] + L[77:91] + ['x'] * 6 + L[91:])[i]],
                         [77, 92, 93, 94, 95, 96, 97])                  # the same seven places as the m68k overlay

    def test_rejects(self):
        L = self.L
        with self.assertRaises(AssertionError):
            U.edit('\n'.join(L[:70] + L[71:]))                         # lines moved
        with self.assertRaises(AssertionError):
            U.edit(self.src.replace('void byte_swap_dir_block_in();', 'void byte_swap_dir_block_in(); '))
        with self.assertRaises(AssertionError):
            U.edit(self.src + '\nbrelse_and_swap(x)')                   # a second definition line

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_brelse_and_swap', 'SECT', '__text', True, 0), ('_m', 'SECT', '__data', True, 0),
                ('_serialize_flag.40', 'SECT', '__data', False, 397), ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)] + \
               [(n, 'UNDF', None, True, 0) for n in U.GONE_UNDEF]
        good = [('_a', 'SECT', '__text', True, 0), ('_m', 'SECT', '__data', True, 0), ('_serialize_flag.38', 'SECT', '__data', False, 397),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        bads = [good + [('_brelse_and_swap', 'SECT', '__text', True, 0)], good[1:],
                good[:2] + [('_other.1', 'SECT', '__data', False, 397)] + good[3:],          # a different local name
                good[:2] + [('_serialize_flag.38', 'SECT', '__data', True, 397)] + good[3:],  # external
                good[:2] + [('_serialize_flag.38', 'SECT', '__data', False, 396)] + good[3:], # another offset
                good[:3] + [('_c', 'COMMON', None, True, 4)] + good[4:],                      # COMMON size
                good + [('_y', 'UNDF', None, True, 0)], good[:4],
                good + [('_z', 'SECT', '__bss', True, 0)], good + [('_i', 'INDR', None, True, 0)],
                [('_m', 'SECT', '__data', True, 4)] + good[:1] + good[2:]]                    # data offset moved
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_changes_859(self):                                  # plan 859: plans 848, 850, 855, 857 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_859()
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o'],
                                                   ['V815__L2_158__ufs_vnodeops.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:3]))          # plan 857 left out
        with self.assertRaises(AssertionError):                           # plan 857 applied twice
            N.apply_changes(v, ch + ch[3:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')

    def test_manifest_entry(self):
        import tempfile, shutil
        d = tempfile.mkdtemp(dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scratch'))
        try:
            open(os.path.join(d, 'output.manifest'), 'w').write('ab 3 stage/x.o\ncd 0 stage/_log/00.err\n')
            self.assertEqual(U.manifest_entry(d, 'stage/x.o'), ('ab', 3))
            self.assertIsNone(U.manifest_entry(d, 'stage/y.o'))
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
