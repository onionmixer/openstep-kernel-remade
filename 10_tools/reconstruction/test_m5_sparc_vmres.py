#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_vmres.py (plan 875)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_vmres as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.m = open(os.path.join(here, U.MAIN), encoding='latin1').read()
        self.L = self.m.split('\n')

    def test_edit(self):
        t = U.edit(self.m)
        n = t.split('\n')
        self.assertEqual(len(n) - 1, 969)
        self.assertEqual(U.unedit(t), self.m)
        self.assertEqual(n[421], '\tsimple_lock_init(&vm_pages_needed_lock);')
        self.assertEqual(n[423:430], [self.L[423], U.MARK[0], '\treturn(round_page(virtual_avail));', U.MARK[1], '\treturn(vavail);', U.MARK[2], '}'])
        self.assertEqual(n[:424], self.L[:424])
        self.assertEqual(n[429:], self.L[425:])
        self.assertEqual([i + 1 for i, l in enumerate(n) if 'plan 875' in l], [425, 427, 429])
        self.assertNotIn('m68k', t)
        self.assertNotEqual('\n'.join(l for l in n if 'plan 875' not in l), self.m)   # markers alone are not the inverse

    def test_rejects(self):
        L = self.L
        for bad in ('\n'.join(L[:424] + ['\treturn (vavail);'] + L[425:]),              # line 425 changed
                    '\n'.join(L[:421] + ['\tsimple_lock_init(&x);'] + L[422:]),          # line 422 changed
                    '\n'.join(L[:275] + ['\textern int\tvirtual_avail;'] + L[276:]),     # line 276 changed
                    '\n'.join(L[:10] + ['/* sparc */'] + L[11:]),                         # an arch word present
                    '\n'.join(L[:10] + ['/* plan 875 */'] + L[11:]),                      # a plan 875 text present
                    self.m + '\n'):                                                       # one more line
            with self.assertRaises(AssertionError):
                U.edit(bad)
        t = U.edit(self.m).split('\n')
        with self.assertRaises(AssertionError):                                          # a stray #endif
            U.unedit('\n'.join(t + [U.MARK[2]]))
        with self.assertRaises(AssertionError):                                          # a marker text changed
            U.unedit('\n'.join([l + ' x' if l == U.MARK[1] else l for l in t]))
        with self.assertRaises(AssertionError):                                          # a marker line missing
            U.unedit('\n'.join([l for l in t if l != U.MARK[1]]))
        with self.assertRaises(AssertionError):                                          # the arm line changed
            U.unedit('\n'.join([('\treturn(virtual_avail);' if l == U.NEW_RET else l) for l in t]))
        with self.assertRaises(AssertionError):                                          # the group twice
            U.unedit('\n'.join(t[:424] + t[424:429] + t[424:]))

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 900), ('_v', 'SECT', '__data', True, 4),
                ('_page_mask', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        good = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 924), ('_v', 'SECT', '__data', True, 4),
                ('_page_mask', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0), ('_virtual_avail', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(1, ('_b', 'SECT', '__text', False, 924)),                 # text binding changed
                good + [('_a', 'SECT', '__text', True, 0)],                    # duplicate
                good + [('_l', 'SECT', '__text', False, 40)],                  # a local symbol
                rep(2, ('_v', 'SECT', '__data', True, 8)),                     # data offset
                rep(3, ('_page_mask', 'COMMON', None, True, 4)),               # COMMON size
                good[:5],                                                      # _virtual_avail missing
                rep(5, ('_virtual_avail', 'UNDF', None, False, 0)),            # _virtual_avail binding
                rep(5, ('_virtual_avail', 'COMMON', None, True, 4)),           # _virtual_avail COMMON
                rep(4, ('_x', 'UNDF', None, False, 0)),                        # existing undefined binding
                good + [('_y', 'UNDF', None, True, 0)],                        # another undefined
                good + [('_z', 'SECT', '__bss', True, 0)]]                     # another section
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)
        self.assertFalse(U.symbol_gate(ctrl + [('_virtual_avail', 'UNDF', None, True, 0)], good + [('_virtual_avail', 'UNDF', None, True, 0)])['ok'])

    def test_changes_876(self):                                  # plan 876: plans 848 ... 874 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_876()
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o'],
                                                   ['V815__L2_158__ufs_vnodeops.o'], ['V815__L2_308__ufs_dir.o'], ['V815__L2_156__ufs_inode.o'],
                                                   ['V815__L2_155__ufs_alloc.o'], ['V815__L2_157__ufs_vfsops.o'], ['V815__L2_306__tcp_input.o'],
                                                   ['V815__L2_171__init_main.o'], ['V815__L2_172__kern_clock.o'], ['V815__L2_130__vfs_dnlc.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:11]))          # plan 874 left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[11:])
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
