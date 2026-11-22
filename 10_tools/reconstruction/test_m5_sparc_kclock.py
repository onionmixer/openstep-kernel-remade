#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_kclock.py (plan 871)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_kclock as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.c = open(os.path.join(here, U.COMMON), encoding='latin1').read()
        self.m = open(os.path.join(here, U.M68K), encoding='latin1').read()

    def test_edit(self):
        t = U.edit(self.c, self.m)
        n = t.split('\n')
        self.assertEqual(len(n) - 1, 400)
        self.assertEqual(U.unedit(t), self.c)
        C = self.c.split('\n')
        self.assertEqual(n[:6], C[:6])
        k = n.index(U.HEAD_D)
        self.assertEqual(n[k - 1], '\tthread = current_thread();')
        self.assertEqual(n[k + 1:k + 6], ['\tnew_hardclock = clock_value(System);', '\tdelta_hardclock = new_hardclock - last_hardclock[cpu_number()];',
                                          U.DIV_D, '\tlast_hardclock[cpu_number()] = new_hardclock;\t/* plan 871 (Darwin): as Darwin 0.1 kern_clock.c:171 */',
                                          '#endif\t/* SIMPLE_CLOCK; plan 871 (SPARC) end */'])
        b = n.index(U.HEAD_B)
        self.assertEqual(n[b:b + 5], [U.HEAD_B, '#import <kernserv/clock_timer.h>', 'extern ns_time_t\tclock_value();', U.LAST_B,
                                      '#endif\t/* SIMPLE_CLOCK; plan 871 (SPARC) end */'])
        self.assertEqual(n[b - 1], C[98])                                 # after common line 99
        self.assertIn('#undef\ttick', n)
        self.assertNotIn('ns_div_val', t)
        self.assertNotIn('plan 455 (m68k)', t)
        self.assertIn('#if\t!m68k && !sparc\t/* plan 822 (183.34) */', n)  # the common overlay's own m68k text stays
        self.assertNotEqual('\n'.join(l for l in n if 'plan 871' not in l), self.c)   # markers alone are not the inverse
        # the SPARC blocks are the plan 455 blocks with only the planned changes
        mb = U.m68k_blocks(self.c, self.m)
        sb = U.sparc_blocks(mb)
        r = lambda l: l.replace('plan 455 (m68k)', 'plan 871 (SPARC)').replace('plan 455 (Darwin)', 'plan 871 (Darwin)')
        self.assertEqual(sb[0], [r(l) for l in mb[0]])
        self.assertEqual(sb[2], [r(l) for l in mb[2]])
        self.assertEqual(sb[4], [r(l) for l in mb[4]])
        self.assertEqual([sb[3][i] for i in (1, 2, 4, 5)], [r(mb[3][i]) for i in (1, 2, 4, 5)])
        self.assertEqual(sb[1][1:3], mb[1][1:3])

    def test_rejects(self):
        M, C = self.m.split('\n'), self.c.split('\n')
        for bad_m in ('\n'.join(M[:185] + ['\tmyticks = ns_div_val(delta_hardclock, 100);'] + M[186:]),   # m68k anchor changed
                      '\n'.join(M[:50] + M[51:]),                                                         # m68k line missing
                      '\n'.join(M[:200] + [M[200] + ' '] + M[201:])):                                     # a common line changed in m68k
            with self.assertRaises(AssertionError):
                U.edit(self.c, bad_m)
        for bad_c in ('\n'.join(C[:200] + [C[200] + ' '] + C[201:]), self.c + '\n', self.c.replace('*/', '*/ /* plan 871 */', 1)):
            with self.assertRaises(AssertionError):
                U.edit(bad_c, self.m)
        t = U.edit(self.c, self.m).split('\n')
        i = [k for k, l in enumerate(t) if 'plan 871 (SPARC) end' in l][0]
        with self.assertRaises(AssertionError):                                            # an end marker missing
            U.unedit('\n'.join(t[:i] + t[i + 1:]))

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 8), ('_m', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        good = ctrl + [('_last_hardclock', 'COMMON', None, True, 8), ('_clock_value', 'UNDF', None, True, 0), ('__udivdi3', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(1, ('_b', 'SECT', '__text', False, 8)),                       # text binding changed
                good + [('_a', 'SECT', '__text', True, 0)],                       # duplicate
                rep(4, ('_last_hardclock', 'COMMON', None, True, 16)),            # COMMON size
                [x for x in good if x[0] != '_last_hardclock'],                   # COMMON missing
                [x for x in good if x[0] != '__udivdi3'],                         # new undefined missing
                good + [('_y', 'UNDF', None, True, 0)],                           # another new undefined
                rep(5, ('_clock_value', 'UNDF', None, False, 0)),                 # new undefined binding
                rep(3, ('_x', 'UNDF', None, False, 0)),                           # undefined binding changed
                good + [('_d', 'SECT', '__data', True, 0)]]                       # another section
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_changes_872(self):                                  # plan 872: plans 848 ... 870 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_872()
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o'],
                                                   ['V815__L2_158__ufs_vnodeops.o'], ['V815__L2_308__ufs_dir.o'], ['V815__L2_156__ufs_inode.o'],
                                                   ['V815__L2_155__ufs_alloc.o'], ['V815__L2_157__ufs_vfsops.o'], ['V815__L2_306__tcp_input.o'],
                                                   ['V815__L2_171__init_main.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:9]))          # plan 870 left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[9:])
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
