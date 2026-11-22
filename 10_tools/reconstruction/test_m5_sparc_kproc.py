#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_kproc.py (plan 883)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_kproc as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.m = open(os.path.join(here, U.MAIN), encoding='latin1').read()
        self.k = open(os.path.join(here, U.M68K), encoding='latin1').read()
        self.err = open(os.path.join(here, U.CTRL_ERR), 'rb').read()
        self.L = self.m.split('\n')

    def test_edit(self):
        km = self.k.split('\n')
        for vid, lines, warn in (('c01', 521, [332, 334, 434, 483]), ('c02', 521, [332, 334, 434, 483]), ('c03', 520, [332, 334, 433, 482])):
            t, lmap = U.edit(self.m, self.k, vid)
            n = t.split('\n')
            self.assertEqual(len(n) - 1, lines, vid)
            self.assertEqual(U.unedit(t), (self.m, vid))
            self.assertEqual([lmap[x] for x in U.WARN_LINES], warn, vid)
            self.assertTrue(all(n[lmap[i] - 1] == self.L[i - 1] for i in range(1, U.MAIN_LINES + 1)))      # the map is right
            self.assertEqual([i + 1 for i, l in enumerate(n) if 'plan 883' in l][:2], [411, 413])
            i2 = n.index(U.MARK[2])
            self.assertEqual(i2 + 1, 421)                                                                    # the #if line is 421
            self.assertEqual(n[i2 + 1:i2 + 1 + len(U.ARMS[vid])], U.ARMS[vid])
            if vid == 'c01':                                                                                 # c01 = the m68k overlay but for the markers
                self.assertEqual(len(km), len(n))
                self.assertEqual([i + 1 for i in range(len(n)) if n[i] != km[i]], [411, 413, 421, 424, 426])
            self.assertNotIn('m68k', t)

    def test_rejects(self):
        L = self.L
        for bad in ('\n'.join(L[:410] + ['static struct posix_proc posix_proc_zero = { 0 };'] + L[411:]),   # template line changed
                    '\n'.join(L[:418] + ['\t*px =posix_proc_zero;'] + L[419:]),                               # copy line changed
                    '\n'.join(L[:10] + ['/* sparc */'] + L[11:]),                                            # an arch word present
                    '\n'.join(L[:10] + ['/* plan 883 */'] + L[11:]),                                         # a plan 883 text present
                    self.m + '\n'):                                                                          # one more line
            with self.assertRaises(AssertionError):
                U.edit(bad, self.k, 'c02')
        with self.assertRaises(AssertionError):                                                             # the m68k overlay changed
            U.edit(self.m, self.k.replace('\tpx->p_pid = 0;', '\tpx->p_pid = 1;', 1), 'c02')
        t = U.edit(self.m, self.k, 'c02')[0].split('\n')
        J = '\n'.join
        with self.assertRaises(AssertionError):                                                             # a stray #endif
            U.unedit(J(t + [U.MARK[4]]))
        with self.assertRaises((AssertionError, ValueError)):                                               # a marker text changed
            U.unedit(J([l + ' x' if l == U.MARK[3] else l for l in t]))
        with self.assertRaises((AssertionError, ValueError)):                                               # a marker line missing
            U.unedit(J([l for l in t if l != U.MARK[1]]))
        with self.assertRaises(AssertionError):                                                             # an arm not one of ARMS
            U.unedit(J([('\tmemset(px, 0, 32);' if l == U.ARMS['c02'][0] else l) for l in t]))

    def test_expected_stderr(self):
        _, lmap = U.edit(self.m, self.k, 'c03')
        e = U.expected_stderr(self.err, lmap)
        self.assertEqual(e, self.err.replace(b'kern_proc.c:427:', b'kern_proc.c:433:').replace(b'kern_proc.c:476:', b'kern_proc.c:482:'))
        self.assertEqual(len(self.err), 618)
        for bad in (self.err + b'src/src/bsd/kern/kern_proc.c:500: warning: x\n', self.err.replace(b'warning:', b'error:', 1), b''):
            with self.assertRaises((AssertionError, KeyError)):
                U.expected_stderr(bad, lmap)

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_orphanpg', 'SECT', '__text', False, 1684), ('_posix_proc_zero', 'SECT', '__const', False, 0),
                ('_proc_count', 'SECT', '__bss', False, 0), ('_c', 'COMMON', None, True, 8), ('_bzero', 'UNDF', None, True, 0)]
        good = [('_a', 'SECT', '__text', True, 0), ('_orphanpg', 'SECT', '__text', False, 1684), ('_proc_count', 'SECT', '__bss', False, 0),
                ('_c', 'COMMON', None, True, 8), ('_bzero', 'UNDF', None, True, 0), ('_memset', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good, 'c02')['ok'])
        self.assertTrue(U.symbol_gate(ctrl, good, 'c03')['ok'])
        self.assertFalse(U.symbol_gate(ctrl, good, 'c01')['ok'])                                 # c01 must not add _memset
        self.assertTrue(U.symbol_gate(ctrl, good[:5], 'c01')['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(0, ('_a', 'SECT', '__text', False, 0)),                                     # text binding changed
                good + [('_a', 'SECT', '__text', True, 0)],                                      # duplicate
                good + [('_posix_proc_zero', 'SECT', '__const', False, 0)],                      # the template kept
                rep(1, ('_orphanpg', 'SECT', '__text', False, 1632)),                            # local moved
                rep(3, ('_c', 'COMMON', None, True, 4)),                                         # COMMON size
                good[:5],                                                                        # _memset missing
                rep(5, ('_memset', 'UNDF', None, False, 0)),                                     # _memset binding
                good + [('_y', 'UNDF', None, True, 0)],                                          # another undefined
                good + [('_z', 'SECT', '__const', True, 0)]]                                     # another section
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b, 'c02')['ok'], b)

    def test_changes_884(self):                                  # plan 884: plans 848 ... 880 once each (882 adds none)
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_884()
        self.assertEqual(len(ch), 14)
        self.assertEqual([sorted(c) for c in ch][-1], ['V815__L2_085__xdr_mbuf_117.o'])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:13]))          # plan 880 left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[13:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')

    def test_cbi_884(self):
        before = {'a', 'mc'}
        good = dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='NOT_MATCH'))
        self.assertEqual(U.cbi_884(before, good, 'k'), {'a', 'mc', 'k'})
        self.assertEqual(U.cbi_884(before, dict(classification=None, l1=dict(verdict='NOT_MATCH')), 'k'), before)
        with self.assertRaises(AssertionError):
            U.cbi_884({'a', 'k'}, good, 'k')
        with self.assertRaises(AssertionError):
            U.cbi_884(before, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='OBJECT_MATCH')), 'k')
        self.assertEqual(before, {'a', 'mc'})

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
