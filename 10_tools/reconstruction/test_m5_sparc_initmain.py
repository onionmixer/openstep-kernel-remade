#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_initmain.py (plan 868)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_initmain as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, U.MAIN), encoding='latin1') as f:
            self.src = f.read()
        self.L = self.src.split('\n')

    def test_edit(self):
        for v in U.VARIANTS:
            t = U.edit(self.src, v)
            n = t.split('\n')
            self.assertEqual(len(n) - 1, U.NEW_LINES[v], v)
            self.assertEqual(U.unedit(t), self.src, v)
            self.assertEqual(n[:226], self.L[:226], v)                              # up to the blank line after task_name unchanged
            self.assertEqual(n[226:233], [U.IF_CH] + U.CH_BODY + [U.ENDIF], v)
            self.assertEqual(sum(l == '\tkmDisableAnimation();' for l in n), 1)
            k = n.index('\tkmDisableAnimation();')
            self.assertEqual((n[k - 2], n[k - 1], n[k + 1]), (self.L[406], U.IF_KM, U.ENDIF))   # right after init_proc = pfind(1);
            self.assertEqual(n[-12:-1], [U.IFN_END] + self.L[538:547] + [U.ENDIF])
            self.assertEqual(U.IFN_DECL in n, v in ('r02', 'r04'))
            self.assertEqual(U.IF_LOOP in n, v in ('r03', 'r04'))
            self.assertNotEqual('\n'.join(l for l in n if 'plan 868' not in l), self.src)   # markers alone are not the inverse
        t = U.edit(self.src, 'r04').split('\n')
        i = t.index(U.IF_LOOP)
        self.assertEqual(t[i:i + 7], [U.IF_LOOP, '\t\tposix_proc_hash[i] = 0;', '\t\tpgrphash[i] = 0;', U.ELSE, self.L[292], self.L[293], U.ENDIF])
        j = t.index(U.IFN_DECL)
        self.assertEqual(t[j:j + 3], [U.IFN_DECL, self.L[250], U.ENDIF])

    def test_rejects(self):
        L = self.L
        for bad in ('\n'.join(L[:406] + ['\tinit_proc = pfind(2);'] + L[407:]),      # anchor changed
                    '\n'.join(L[:100] + L[101:225] + [''] + L[225:]),               # task_name moved by one line
                    '\n'.join(L[:10] + ['/* plan 868 */'] + L[11:]),                # tag present
                    '\n'.join(L[:10] + ['#if sparc'] + L[11:]),                     # sparc present
                    '\n'.join(L[:10] + ['\tkmDisableAnimation();'] + L[11:]),       # call already present
                    self.src + '\n'):                                               # one more line
            with self.assertRaises(AssertionError):
                U.edit(bad, 'r01')
        with self.assertRaises(AssertionError):
            U.edit(self.src, 'r05')
        t = U.edit(self.src, 'r03').split('\n')
        self.assertNotEqual(U.unedit('\n'.join(t[:t.index(U.ELSE)] + t[t.index(U.ELSE) + 1:])), self.src)   # #else missing: not the 07 file
        for bad in (t + [U.ENDIF],                                                    # stray #endif
                    [l.replace('plan 868 (SPARC)', 'plan 868 (SPARC) x') if l == U.IF_KM else l for l in t]):   # marker text changed
            with self.assertRaises(AssertionError):
                U.unedit('\n'.join(bad))

    def test_edit869(self):                                      # plan 869
        r01 = U.edit(self.src, 'r01')
        want = {'s01': ['\t\tposix_proc_hash[i] = (struct posix_proc *)(pgrphash[i] = 0);'],
                's02': ['\t\tpgrphash[i] = (struct pgrp *)(posix_proc_hash[i] = 0);'],
                's03': ['\t\tposix_proc_hash[i] = pgrphash[i] = 0;'],
                's04': ['\t\tposix_proc_hash[i] = (struct posix_proc *)(pgrphash[i] = 0, 0);'],
                's05': ['\t\t{', '\t\t\tregister struct posix_proc **pp = &posix_proc_hash[i];', '\t\t\tpgrphash[i] = 0;', '\t\t\t*pp = 0;', '\t\t}']}
        self.assertEqual(sorted(want), sorted(U.V869))
        for v in U.V869:
            t = U.edit869(self.src, v)
            n = t.split('\n')
            self.assertEqual(len(n) - 1, {'s05': 567}.get(v, 563), v)
            self.assertEqual(U.arm869(t), want[v], v)                                # the exact SPARC arm of the plan
            self.assertEqual(U.unedit869(t), self.src, v)
            i = n.index(U.IF869)
            self.assertEqual(n[i - 1], '\tfor (i = 0; i < 64; i++) {')
            self.assertEqual(n[i + 1 + len(want[v]):i + 5 + len(want[v])], [U.ELSE869, '\t\tpgrphash[i] = 0;', '\t\tposix_proc_hash[i] = 0;', U.ENDIF869])
            self.assertEqual('\n'.join(n[:i] + n[i + 2 + len(want[v]):i + 4 + len(want[v])] + n[i + 5 + len(want[v]):]), r01)   # arm and markers off = r01
            self.assertEqual(U.edit_any(self.src, v), t)
        with self.assertRaises(AssertionError):
            U.edit869(self.src, 'r01')
        with self.assertRaises(AssertionError):
            U.edit869(self.src.replace('\t\tposix_proc_hash[i] = 0;', '\t\tposix_proc_hash[i] = 1;'), 's01')
        t = U.edit869(self.src, 's01').split('\n')
        with self.assertRaises(AssertionError):                                         # a second plan 869 marker
            U.unedit869('\n'.join(t + [U.ENDIF869]))
        self.assertEqual((U.stage_dir('s01'), U.rid('s01'), U.outname('s01')),
                         ('08_build/runs/tools/m5p869-stage-s01', 'm5p869-sparc-s01', 'P869s01__L2_171__init_main.o'))
        self.assertEqual((U.stage_dir('r01'), U.rid('r01'), U.outname('r01')),
                         ('08_build/runs/tools/m5p868-stage-r01', 'm5p868-sparc-r01', 'P868r01__L2_171__init_main.o'))

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_s', 'SECT', '__text', False, 40), ('_v', 'SECT', '__data', True, 0), ('_w', 'SECT', '__data', True, 4),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        good = [('_a', 'SECT', '__text', True, 0), ('_s', 'SECT', '__text', False, 4), ('_v', 'SECT', '__data', True, 0), ('_w', 'SECT', '__data', True, 4),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0), ('_kmDisableAnimation', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(1, ('_s', 'SECT', '__text', True, 4)),                       # text binding changed
                good + [('_a', 'SECT', '__text', True, 0)],                       # duplicate
                rep(3, ('_w', 'SECT', '__data', True, 8)),                        # external data offset
                good + [('_l.3', 'SECT', '__data', False, 12)],                   # new local data
                rep(4, ('_c', 'COMMON', None, True, 4)),                          # COMMON size
                good[:6],                                                         # _kmDisableAnimation missing
                good + [('_y', 'UNDF', None, True, 0)],                           # another new undefined
                rep(5, ('_x', 'UNDF', None, False, 0)),                           # undefined binding changed
                rep(6, ('_kmDisableAnimation', 'UNDF', None, False, 0)),          # new undefined not external
                good + [('_z', 'SECT', '__bss', True, 0)]]
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)
        self.assertFalse(U.symbol_gate(ctrl + [('_kmDisableAnimation', 'UNDF', None, True, 0)], good)['ok'])   # already in the control

    def test_changes_870(self):                                  # plan 870: plans 848 ... 867 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_870()
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o'],
                                                   ['V815__L2_158__ufs_vnodeops.o'], ['V815__L2_308__ufs_dir.o'], ['V815__L2_156__ufs_inode.o'],
                                                   ['V815__L2_155__ufs_alloc.o'], ['V815__L2_157__ufs_vfsops.o'], ['V815__L2_306__tcp_input.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:8]))          # plan 867 left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[8:])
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
