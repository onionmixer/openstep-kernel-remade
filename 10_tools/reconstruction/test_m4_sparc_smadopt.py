#!/usr/bin/env python3
"""test_m4_sparc_smadopt.py -- plan 957: tests of m4_sparc_smadopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_smadopt as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        bt = open(X.BASE_CMD[0]).read()
        pr = X.probe_lines()
        runs, exps = X.adopt_lines(bt, {u: v[:3] for u, v in pr.items()})
        br = [l for l in bt.split('\n') if l.startswith('RUN ')]
        be = [l for l in bt.split('\n') if l.startswith('EXPECT ')]
        self.assertEqual((len(runs), len(exps)), (492, 247))
        self.assertEqual([r.replace('V957__', 'V953__') for r in runs[:484]], br)
        self.assertEqual([e.replace('V957__', 'V953__') for e in exps[:243]], be)
        for j, (u, k) in enumerate(X.UNITS):
            dep, comp, pout, pi = pr[u]
            self.assertEqual(runs[484 + 2 * j], dep.replace('-M src/src/machdep/m68k/%s.c' % u, '-M src/src/machdep/sparc/%s.c' % u))
            self.assertEqual(runs[485 + 2 * j], comp.replace(' -c src/src/machdep/m68k/%s.c ' % u, ' -c src/src/machdep/sparc/%s.c ' % u)
                             .replace('stage/' + pout, 'stage/V957__%s__%s.o' % (k, u)))
            self.assertEqual(exps[243 + j], 'EXPECT V957__%s__%s.o' % (k, u))
        with self.assertRaises(AssertionError):
            X.adopt_lines(bt.replace('V953__', 'V95X__'), {u: v[:3] for u, v in pr.items()})
        bad = {u: v[:3] for u, v in pr.items()}
        bad['APM'] = (bad['APM'][0], bad['APM'][1], 'P955__L2_349__APM.o')
        with self.assertRaises(AssertionError):                                   # not the p01 probe output
            X.adopt_lines(bt, bad)
        d, c, o = pr['APM'][:3]
        with self.assertRaises(AssertionError):                                   # another source
            X.move_pair(d.replace('APM.c', 'APX.c'), c, 'APM', 'S4_014', o)

    def test_dep_tokens(self):
        t = 'a.o: src/x/m.c src/h.h \\\n  src/k.h\n'
        self.assertEqual(X.dep_tokens(t, 'src/x/m.c', 'src/y/m.c'), ['a.o:', 'src/y/m.c', 'src/h.h', 'src/k.h'])
        with self.assertRaises(AssertionError):
            X.dep_tokens(t, 'src/z/m.c', 'src/y/m.c')

    def test_accept_readme(self):
        S = {k: True for k in X.ACCEPT_KEYS}
        self.assertTrue(X.accept(S))
        for k in X.ACCEPT_KEYS:
            self.assertFalse(X.accept(dict(S, **{k: False})), k)
        before = ['x%d' % i for i in range(61)]
        before[10] = ' '.join(X.TOK16)
        good = list(before)
        good[45] = before[45] + ' 가운데 구간의 작은 넷 `next_table` … ' + ' '.join('`sparc/src/machdep/sparc/%s.c`' % u for u, k in X.UNITS) + ' `--plan 957`'
        self.assertTrue(X.readme_sentence_ok(good, before))
        for extra in [' ' + t for t in X.TOK16] + [' `sparc/src/machdep/sparc/APM.c`', ' `--plan 957`']:
            self.assertFalse(X.readme_sentence_ok(good[:45] + [good[45] + extra] + good[46:], before), extra)


if __name__ == '__main__':
    unittest.main(verbosity=2)
