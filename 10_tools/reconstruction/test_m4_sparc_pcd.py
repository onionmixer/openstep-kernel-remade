#!/usr/bin/env python3
"""test_m4_sparc_pcd.py -- plan 1008: tests of m4_sparc_pcd.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_pcd as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DFL = ['-dr', '-dj', '-ds', '-dL', '-dt', '-df', '-dc', '-dS', '-dl', '-dg', '-dR', '-dJ', '-dd']


class Tst(unittest.TestCase):
    def test_dflags_same_as_951(self):
        self.assertEqual(X.ckd().DFLAGS, DFL)
        self.assertEqual(X.ckd().PASSES, ['rtl', 'jump', 'cse', 'loop', 'cse2', 'flow', 'combine', 'sched', 'lreg', 'greg', 'sched2', 'jump2', 'dbr'])

    def test_dump_line(self):
        os.chdir(ROOT)
        comp = X.p03_compile_line()
        w = comp.split()
        got = X.dump_line(comp, 'd01', X.REL, DFL).split()
        want = ['RUNIN', 'stage/d01']
        for i, x in enumerate(w[1:], 1):
            if w[i - 1] in ('-imacros', '-c'):
                x = '@R/' + x
            elif w[i - 1] == '-o':
                x = '@R/stage/d01/pcb.o'
            elif x.startswith('-Isrc/'):
                x = '-I@R/src/' + x[len('-Isrc/'):]
            if x == '-g':
                want += DFL
            want.append(x)
        self.assertEqual(got, want)
        self.assertIn('@R/src/src/machdep/sparc/pcb.c', got)
        v = X.dump_line(comp, 'v01', X.VREL('v01'), DFL).split()
        self.assertEqual(v[v.index('-c') + 1], '@R/src/src/m4probe1008/v01/pcb.c')
        self.assertEqual(v[v.index('-o') + 1], '@R/stage/v01/pcb.o')
        for bad in (comp.replace(' -g ', ' -dr -g '), comp.replace(X.P03_OUT, 'stage/x.o'), comp.replace(' -Isrc/nextdev ', ' ')):
            with self.assertRaises(AssertionError):
                X.dump_line(bad, 'd01', X.REL, DFL)
        with self.assertRaises(AssertionError):
            X.dump_line(comp, 'd01', 'src/../x.c', DFL)

    def test_cmdfile_parses(self):
        os.chdir(ROOT)
        comp = X.p03_compile_line()
        text = '# t\n' + X.dump_line(comp, 'd01', X.REL, DFL) + '\nEXPECT d01/pcb.o\n'
        runs, exps = X.check_parse(text)[:2]
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0][:3], ['RUNIN', 'stage/d01', '/bin/cc'])
        self.assertEqual(exps, ['d01/pcb.o'])
        self.assertFalse(os.path.exists('scratch/p1008/_parse_check.cmd'))
        with self.assertRaises(SystemExit):
            X.check_parse('RUNIN stage/d01 /bin/cc -imacros@R/src/x.h -c @R/src/a.c\n')

    def test_func_slice(self):
        t = '\n'.join([';; Function a', '', '(insn 1 0 2 (set (reg 8) (const_int 0)) -1 (nil)', '    (nil))', '',
                       ';; Reorg pass #1:', ';; Reorg function #0', ';; 3 insns needing delay slots', ';; 1 got 0 delays, 2 got 1 delays', ';; ', '',
                       ';; Function set_thread_state', '', '(insn 5 4 6 (set (reg 9) (const_int 1)) -1 (nil)', '    (nil))', '',
                       ';; Reorg pass #1:', ';; Reorg function #0', ';; 9 insns needing delay slots', '',
                       ';; Function c', ''])
        body, stats = X.func_slice(t, 'set_thread_state')
        self.assertEqual(body[0], ';; Function set_thread_state')
        self.assertFalse(any('Reorg' in l for l in body))
        self.assertTrue(any(l.startswith('(insn 5 ') for l in body))
        self.assertEqual(stats, [';; Reorg pass #1:', ';; Reorg function #0', ';; 3 insns needing delay slots', ';; 1 got 0 delays, 2 got 1 delays'])
        with self.assertRaises(AssertionError):
            X.func_slice(t, 'missing')

    def test_records_sequence(self):
        os.chdir(ROOT)
        L = open('08_build/runs/m4p951-d01/out/d01/in_cksum.c.dbr', encoding='latin-1').read().split('\n')
        body, stats = X.func_slice('\n'.join(L), 'in_cksum')
        self.assertEqual(stats[0], ';; Reorg pass #1:')
        self.assertEqual(stats[2], ';; 23 insns needing delay slots')
        R = X.records(body)
        seq = [r for r in R if r[0] == 350][0]
        self.assertEqual([(u, k) for u, k, t in seq[3]], [(17, 'jump_insn'), (49, 'insn')])
        self.assertIn('REG_DEAD (reg:CC 0 %g0)', seq[3][0][2])
        seq2 = [r for r in R if r[0] == 353][0]
        self.assertEqual([(u, k) for u, k, t in seq2[3]], [(20, 'jump_insn'), (52, 'insn/s')])
        seq3 = [r for r in R if r[0] == 317][0]
        self.assertEqual([(u, k) for u, k, t in seq3[3]], [(118, 'call_insn'), (116, 'insn')])
        self.assertIn('REG_UNUSED (reg:SI 15 %o7)', seq3[3][0][2])
        self.assertNotIn('REG_UNUSED', seq3[3][1][2])
        self.assertEqual([r[3] for r in R if r[0] == 16], [[]])

    def test_variant_ok(self):
        os.chdir(ROOT)
        base = open(X.P03_SRC, encoding='latin1').read()
        B = base.split('\n')
        a = B.index('set_thread_state(thread_t thread, thread_state_t tstate, unsigned int count)') - 1
        good = B[:a] + [X.MARK('v01')] + B[a:]
        i = good.index('\tpcb = thread->pcb;')
        good[i] = '\tpcb = (thread)->pcb;'
        self.assertTrue(X.variant_ok(base, '\n'.join(good), 'v01'))
        self.assertFalse(X.variant_ok(base, '\n'.join(good), 'v02'))                        # wrong marker
        self.assertFalse(X.variant_ok(base, '\n'.join(B[:a] + B[a:]), 'v01'))               # no marker, no change
        self.assertFalse(X.variant_ok(base, '\n'.join(B[:a] + [X.MARK('v01')] + B[a:]), 'v01'))   # marker only: no change in the function
        out = list(good)
        out[out.index('set_thread_fpstate(thread_t thread, thread_state_t tstate, unsigned int count)') + 2] += ' '
        self.assertFalse(X.variant_ok(base, '\n'.join(out), 'v01'))                         # a change outside the function
        mv = B[:a - 1] + [X.MARK('v01')] + B[a - 1:]
        mv[mv.index('\tpcb = thread->pcb;')] = '\tpcb = (thread)->pcb;'
        self.assertFalse(X.variant_ok(base, '\n'.join(mv), 'v01'))                          # marker not right before the return type
        big = list(good)
        j = big.index('\tpcb = (thread)->pcb;')
        big[j:j + 1] = ['\tpcb = (thread)->pcb;'] + ['\t;'] * 11
        self.assertFalse(X.variant_ok(base, '\n'.join(big), 'v01'))                         # 1 marker + 2 + 11 > 12
        ok = list(good)
        ok[j:j + 1] = ['\tpcb = (thread)->pcb;'] + ['\t;'] * 9
        self.assertTrue(X.variant_ok(base, '\n'.join(ok), 'v01'))                           # 1 + 2 + 9 = 12

    def test_body_of(self):
        self.assertEqual(X.body_of('(insn 5 4 6 (set (reg 9) (const_int 1)) -1 (nil)'), '(set (reg 9) (const_int 1)) -1 (nil)')


if __name__ == '__main__':
    unittest.main()
