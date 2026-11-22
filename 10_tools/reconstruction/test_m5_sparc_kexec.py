#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_kexec.py (plan 887)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_kexec as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.m = open(os.path.join(here, U.MAIN), encoding='latin1').read()
        self.L = self.m.split('\n')

    def test_edit(self):
        t, lmap = U.edit(self.m)
        n = t.split('\n')
        self.assertEqual(len(n) - 1, 746)
        self.assertEqual(U.unedit(t), self.m)
        self.assertTrue(all(n[lmap[i] - 1] == self.L[i - 1] for i in range(1, U.MAIN_LINES + 1)))        # the map is right
        self.assertEqual(sorted(lmap), list(range(1, U.MAIN_LINES + 2)))                   # + the empty piece after the last newline
        self.assertEqual(n[34:37], U.INC_GROUP)
        self.assertEqual(lmap[34], 34)
        self.assertEqual(lmap[35], 38)
        s = lmap[443] - 1                                                    # 0-based new index of 07 line 443
        self.assertEqual(n[s - 14], U.STACK_IF)
        self.assertEqual(n[s - 13:s - 1], U.STACK_ARM)
        self.assertEqual(n[s - 1], U.ELSE)
        self.assertEqual(n[s:s + 5], self.L[442:447])
        self.assertEqual(n[s + 5], U.ENDIF)
        self.assertEqual(lmap[448], lmap[447] + 2)
        q = lmap[475] - 1
        self.assertEqual(n[q - 4], U.PC_IF)
        self.assertEqual(n[q - 3:q - 1], U.PC_ARM)
        self.assertEqual(n[q - 1], U.ELSE)
        self.assertEqual(n[q:q + 8], self.L[474:482])
        self.assertEqual(n[q + 8], U.ENDIF)
        self.assertEqual(lmap[483], lmap[482] + 2)
        tags = [i + 1 for i, l in enumerate(n) if U.TAG in l]
        self.assertEqual(len(tags), 8)
        self.assertEqual(sum('sparc' in l for l in n), 4)                   # the three #if lines and the #import line
        self.assertNotIn('m68k', t)
        # braces: the text with the #if sparc arms taken (the #else sides dropped) balances as 07 does
        on, mode = [], None
        for l in n:
            if U.TAG in l:
                mode = 'arm' if l.startswith('#if') else ('else' if l == U.ELSE else None)
                continue
            if mode != 'else':
                on.append(l)
        self.assertEqual(sum(l.count('{') - l.count('}') for l in on), sum(l.count('{') - l.count('}') for l in self.L))
        self.assertEqual(len(on), U.MAIN_LINES + 1 + 1 + 12 - 5 + 2 - 8)      # + the #import line + the two arms - the two #else sides

    def test_rejects(self):
        L = self.L
        J = '\n'.join
        for bad in (J(L[:33] + ['#import <machine/reg.h> '] + L[34:]),                                  # include anchor changed
                    J(L[:444] + ['\t\tap = ucp - na*NBPW - 2*NBPW;'] + L[445:]),                        # stack anchor changed
                    J(L[:481] + ['\tu.u_ar0[PC] = load_result.entry_point;'] + L[482:]),                # pc anchor changed
                    J(L[:477] + ['\t\tsp = u.u_ar0[SP] - 4;'] + L[478:]),                               # a dyld line changed
                    J(L[:10] + ['/* sparc */'] + L[11:]),                                               # an arch word present
                    J(L[:10] + ['/* m68k */'] + L[11:]),
                    J(L[:10] + ['/* plan 887 */'] + L[11:]),                                            # a plan 88x text present
                    self.m + '\n',                                                                      # one more line
                    J(L[:100] + [L[442]] + L[100:-2] + [L[-1]])):                                       # the unixproc line twice
            with self.assertRaises(AssertionError):
                U.edit(bad)
        t = U.edit(self.m)[0].split('\n')
        with self.assertRaises(AssertionError):                                                         # a stray #endif
            U.unedit(J(t + [U.ENDIF]))
        with self.assertRaises(AssertionError):                                                         # a marker without its #if
            U.unedit(J([l for l in t if l != U.PC_IF]))
        with self.assertRaises(AssertionError):                                                         # the marker text changed
            U.unedit(J([l.replace(U.TAG, 'plan 886 (SPARC)') if l == U.STACK_IF else l for l in t]))
        changed = J([('\t\t\tu.u_ar0[SP] = ap - 64;' if l == '\t\t\tu.u_ar0[SP] = ap - WINDOWSIZE;' else l) for l in t])
        self.assertEqual(U.unedit(changed), self.m)                                                     # an arm line changed: unedit still gives 07,
        self.assertNotEqual(changed, J(t))                                                              # so the stage check compares the whole text

    def test_symbol_gate(self):
        ctrl = [('_execve', 'SECT', '__text', True, 0), ('_load_return_to_errno', 'SECT', '__text', False, 3568),
                ('_other_init.88', 'SECT', '__data', False, 392), ('_d', 'SECT', '__data', True, 8),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        good = [('_execve', 'SECT', '__text', True, 0), ('_load_return_to_errno', 'SECT', '__text', False, 3624),
                ('_other_init.88', 'SECT', '__data', False, 392), ('_d', 'SECT', '__data', True, 8),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        self.assertFalse(U.symbol_gate(ctrl, ctrl)['ok'])                                               # local at the control place

        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(0, ('_execve', 'SECT', '__text', False, 0)),                                 # text binding changed
                good + [('_execve', 'SECT', '__text', True, 0)],                                  # duplicate
                rep(1, ('_load_return_to_errnO', 'SECT', '__text', False, 3624)),                 # local name
                rep(2, ('_other_init.88', 'SECT', '__data', False, 396)),                         # local data place
                rep(3, ('_d', 'SECT', '__data', True, 12)),                                       # data offset
                rep(4, ('_c', 'COMMON', None, True, 4)),                                          # COMMON size
                good[:5],                                                                         # an undefined missing
                rep(5, ('_x', 'UNDF', None, False, 0)),                                           # undefined binding
                good + [('_y', 'UNDF', None, True, 0)],                                           # another undefined
                good + [('_z', 'SECT', '__bss', True, 0)]]                                        # another section
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_changes_888(self):                                  # plan 888: plans 848 ... 880 and 886 once each (882, 884 add none)
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_888()
        self.assertEqual(len(ch), 15)
        self.assertEqual([sorted(c) for c in ch][-1], ['V815__L2_175__vm_kern.o'])
        self.assertEqual([sorted(c) for c in ch][-2], ['V815__L2_085__xdr_mbuf_117.o'])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:14]))
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[14:])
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
