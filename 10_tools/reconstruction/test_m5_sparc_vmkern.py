#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_vmkern.py (plan 885)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_vmkern as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.m = open(os.path.join(here, U.MAIN), encoding='latin1').read()
        self.k = open(os.path.join(here, U.M68K), encoding='latin1').read()
        self.err = open(os.path.join(here, U.CTRL_ERR), 'rb').read()
        self.L = self.m.split('\n')

    def test_edit(self):
        t, lmap = U.edit(self.m, self.k)
        n = t.split('\n')
        km = self.k.split('\n')
        self.assertEqual(len(n) - 1, 742)
        self.assertEqual(U.unedit(t), self.m)
        self.assertTrue(all(n[lmap[i] - 1] == self.L[i - 1] for i in range(1, U.MAIN_LINES + 1)))        # the map is right
        self.assertEqual([lmap[x] for x in U.WARN_LINES], [714, 740])
        mpos = [i + 1 for i, l in enumerate(km) if U.M68K_TAG in l]
        spos = [i + 1 for i, l in enumerate(n) if U.TAG in l]
        k511 = lmap[511]
        self.assertEqual(n[k511 - 4:k511 - 1], U.MB_GROUP[:3])
        self.assertEqual(n[k511 - 1], U.MB_OLD)
        self.assertEqual(n[k511], U.MB_GROUP[4])
        self.assertEqual(spos, [p for p in mpos if p < k511 - 3] + [k511 - 3, k511 - 1, k511 + 1] + [p + 4 for p in mpos if p > k511 - 3])
        # outside the mb group the SPARC text is the m68k overlay with only the marker lines changed
        rest = n[:k511 - 4] + [n[k511 - 1]] + n[k511 + 1:]                                            # the 4 added lines out, 07 line 511 kept
        self.assertEqual(len(rest), len(km))
        self.assertEqual([i + 1 for i in range(len(km)) if rest[i] != km[i]], mpos)
        self.assertNotIn('m68k', t)
        self.assertIn('\tif (find_space)', n)

    def test_rejects(self):
        L = self.L
        for bad in ('\n'.join(L[:510] + ['\tif (map != mb_map && map != swapfs_bit_map)'] + L[511:]),     # mb anchor changed
                    '\n'.join(L[:10] + ['/* sparc */'] + L[11:]),                                     # an arch word present
                    '\n'.join(L[:10] + ['/* plan 885 */'] + L[11:]),                                  # a plan 88x text present
                    self.m + '\n'):                                                                   # one more line
            with self.assertRaises(AssertionError):
                U.edit(bad, self.k)
        with self.assertRaises(AssertionError):                                                      # the m68k overlay changed outside an arm
            U.edit(self.m, self.k.replace('\tif (result = vm_map_find(map,', '\tif (result = vm_map_find (map,', 1))
        t = U.edit(self.m, self.k)[0].split('\n')
        J = '\n'.join
        with self.assertRaises(AssertionError):                                                      # a stray #endif
            U.unedit(J(t + ['#endif\t/* plan 885 (SPARC) */']))
        with self.assertRaises(AssertionError):                                                      # a marker without its #if
            U.unedit(J([l for l in t if not l.startswith('#if\tsparc\t/* plan 885 (SPARC): the SPARC original checks')]))
        changed = J([('\tif (map != mb_map )' if l == '\tif (map != mb_map)' else l) for l in t])     # an arm line changed: unedit still gives 07,
        self.assertEqual(U.unedit(changed), self.m)                                                   # so the stage check compares the whole text
        self.assertNotEqual(changed, J(t))

    def test_expected_stderr(self):
        _, lmap = U.edit(self.m, self.k)
        e = U.expected_stderr(self.err, lmap)
        self.assertEqual(e, self.err.replace(b'vm_kern.c:680:', b'vm_kern.c:714:').replace(b'vm_kern.c:706:', b'vm_kern.c:740:'))
        self.assertEqual(len(self.err), 330)
        for bad in (self.err + self.err, self.err.replace(b'warning:', b'error:', 1), b''):
            with self.assertRaises((AssertionError, KeyError)):
                U.expected_stderr(bad, lmap)

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_kmem_alloc_prim', 'SECT', '__text', False, 0), ('_kmem_alloc_pages', 'SECT', '__text', False, 876),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0), ('_swapfs_bit_map', 'UNDF', None, True, 0), ('_swapfs_rem_map', 'UNDF', None, True, 0)]
        good = [('_a', 'SECT', '__text', True, 0), ('_kmem_alloc_prim', 'SECT', '__text', False, 0), ('_kmem_alloc_pages', 'SECT', '__text', False, 900),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(0, ('_a', 'SECT', '__text', False, 0)),                                # text binding changed
                good + [('_a', 'SECT', '__text', True, 0)],                                 # duplicate
                rep(2, ('_kmem_alloc_pages', 'SECT', '__text', False, 876)),                # local at the control place
                rep(3, ('_c', 'COMMON', None, True, 4)),                                    # COMMON size
                good + [('_swapfs_bit_map', 'UNDF', None, True, 0)],                        # a swapfs undefined kept
                good[:4],                                                                   # another undefined missing
                rep(4, ('_x', 'UNDF', None, False, 0)),                                     # undefined binding
                good + [('_y', 'UNDF', None, True, 0)],                                     # another undefined
                good + [('_z', 'SECT', '__bss', True, 0)]]                                  # another section
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_changes_886(self):                                  # plan 886: plans 848 ... 880 once each (882, 884 add none)
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_886()
        self.assertEqual(len(ch), 14)
        self.assertEqual([sorted(c) for c in ch][-1], ['V815__L2_085__xdr_mbuf_117.o'])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:13]))
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[13:])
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
