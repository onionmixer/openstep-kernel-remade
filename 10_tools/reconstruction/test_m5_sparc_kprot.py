#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_kprot.py (plan 877)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_kprot as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.m = open(os.path.join(here, U.MAIN), encoding='latin1').read()
        self.L = self.m.split('\n')
        self.err = open(os.path.join(here, U.CTRL_ERR), 'rb').read()

    def test_edit(self):
        t = U.edit(self.m)
        n = t.split('\n')
        self.assertEqual(len(n) - 1, 631)
        self.assertEqual(U.unedit(t), self.m)
        self.assertEqual([i + 1 for i, l in enumerate(n) if 'plan 877' in l], [278, 285, 293, 320, 327, 335])
        self.assertEqual(n[278:284], U.GROUPS[0][2])
        self.assertEqual(n[285:292], self.L[277:284])
        self.assertEqual(n[320:326], U.GROUPS[1][2])
        self.assertEqual(n[327:334], self.L[310:317])
        self.assertEqual(n[:277], self.L[:277])
        self.assertEqual(n[335:], self.L[317:])
        self.assertEqual(n[293:319], self.L[284:310])
        self.assertEqual(n.index('\tkfree(cr, sizeof(*cr));') + 1, 529)                     # the warning line moves 511 -> 529
        self.assertEqual(self.L.index('\tkfree(cr, sizeof(*cr));') + 1, 511)
        self.assertNotEqual('\n'.join(l for l in n if 'plan 877' not in l), self.m)

    def test_rejects(self):
        L = self.L
        for bad in ('\n'.join(L[:283] + ['\t\truid = uid;'] + L[284:]),                     # a group line changed
                    '\n'.join(L[:310] + ['\tif (!suser())  {'] + L[311:]),                  # the second group changed
                    '\n'.join(L[:261] + ['setuid()'] + L[262:]),                            # a name line changed
                    '\n'.join(L[:10] + ['/* sparc */'] + L[11:]),                           # an arch word present
                    '\n'.join(L[:10] + ['/* plan 877 */'] + L[11:]),                        # a plan 877 text present
                    self.m + '\n'):                                                         # one more line
            with self.assertRaises(AssertionError):
                U.edit(bad)
        t = U.edit(self.m).split('\n')
        J = '\n'.join
        with self.assertRaises(AssertionError):                                            # a stray #endif
            U.unedit(J(t + [U.MARK[2]]))
        with self.assertRaises(AssertionError):                                            # a marker text changed
            U.unedit(J([l + ' x' if l == U.MARK[1] else l for l in t]))
        with self.assertRaises(AssertionError):                                            # a marker line missing
            U.unedit(J(t[:284] + t[285:]))
        with self.assertRaises(AssertionError):                                            # a line of the sparc arm changed
            U.unedit(J(t[:279] + ['\t\truid = uid;'] + t[280:]))
        with self.assertRaises(AssertionError):                                            # one group twice
            U.unedit(J(t[:293] + t[277:293] + t[293:]))
        g1, g2 = t[277:293], t[319:335]
        with self.assertRaises(AssertionError):                                            # the two groups exchanged
            U.unedit(J(t[:277] + g2 + t[293:319] + g1 + t[335:]))
        with self.assertRaises(AssertionError):                                            # one group only
            U.unedit(J(t[:277] + self.L[277:284] + t[293:]))

    def test_edit878(self):                                      # plan 878: s01
        t = U.edit878(self.m)
        n = t.split('\n')
        J = '\n'.join
        self.assertEqual(len(n) - 1, 635)
        self.assertEqual(U.unedit878(t), self.m)
        self.assertEqual([i + 1 for i, l in enumerate(n) if 'plan 878' in l], [278, 287, 295, 322, 331, 339])
        self.assertEqual(n[278:286], U.GROUPS878[0][2])
        self.assertEqual(n[287:294], self.L[277:284])
        self.assertEqual(n[322:330], U.GROUPS878[1][2])
        self.assertEqual(n[331:338], self.L[310:317])
        self.assertEqual(n[:277], self.L[:277])
        self.assertEqual(n[295:321], self.L[284:310])
        self.assertEqual(n[339:], self.L[317:])
        self.assertEqual(n.index('\tkfree(cr, sizeof(*cr));') + 1, 533)
        self.assertEqual(U.GROUPS878[0][2][2], '\telse if (uid == ruid || uid == svuid)')
        self.assertEqual(U.GROUPS878[1][2][2], '\telse if (gid == rgid || gid == svgid)')
        self.assertNotIn('plan 877', t)
        with self.assertRaises(AssertionError):                                            # the r01 form is not s01
            U.unedit878(U.edit(self.m))
        with self.assertRaises(AssertionError):
            U.unedit(t)
        with self.assertRaises(AssertionError):                                            # a stray #endif
            U.unedit878(J(n + [U.MARK878[2]]))
        with self.assertRaises(AssertionError):                                            # a marker text changed
            U.unedit878(J([l + ' x' if l == U.MARK878[1] else l for l in n]))
        with self.assertRaises(AssertionError):                                            # a marker line missing
            U.unedit878(J(n[:286] + n[287:]))
        with self.assertRaises(AssertionError):                                            # a line of the sparc arm changed
            U.unedit878(J(n[:281] + ['\t\t{ }'] + n[282:]))
        with self.assertRaises(AssertionError):                                            # one group twice
            U.unedit878(J(n[:295] + n[277:295] + n[295:]))
        g1, g2 = n[277:295], n[321:339]
        with self.assertRaises(AssertionError):                                            # the two groups exchanged
            U.unedit878(J(n[:277] + g2 + n[295:321] + g1 + n[339:]))
        with self.assertRaises(AssertionError):                                            # one group only
            U.unedit878(J(n[:277] + self.L[277:284] + n[295:]))
        L = self.L
        for bad in ('\n'.join(L[:283] + ['\t\truid = uid;'] + L[284:]), '\n'.join(L[:10] + ['/* sparc */'] + L[11:]),
                    '\n'.join(L[:10] + ['/* plan 878 */'] + L[11:]), self.m + '\n'):
            with self.assertRaises(AssertionError):
                U.edit878(bad)
        self.assertEqual(U.expected_stderr(self.err, U.WARN_LINE_878), self.err.replace(b'kern_prot.c:511:', b'kern_prot.c:533:'))

    def test_expected_stderr(self):
        e = U.expected_stderr(self.err)
        self.assertEqual(e, self.err.replace(b'kern_prot.c:511:', b'kern_prot.c:529:'))
        self.assertNotEqual(e, self.err)
        self.assertEqual(len(self.err), 162)
        for bad in (self.err + self.err,                                                     # another diagnostic
                    self.err.replace(b'511', b'512'),                                        # another line
                    self.err.replace(b'warning:', b'error:'),                                # an error
                    b''):
            with self.assertRaises(AssertionError):
                U.expected_stderr(bad)

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 900), ('_v', 'SECT', '__data', True, 0),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        good = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 924), ('_v', 'SECT', '__data', True, 0),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(1, ('_b', 'SECT', '__text', False, 924)),                 # text binding changed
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
