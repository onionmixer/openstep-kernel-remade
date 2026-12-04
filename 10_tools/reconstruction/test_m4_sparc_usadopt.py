#!/usr/bin/env python3
"""test_m4_sparc_usadopt.py -- plan 959: tests of m4_sparc_usadopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_usadopt as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        bt = open(X.BASE_CMD[0]).read()
        dep, comp, pout = X.probe_lines()
        runs, exps = X.adopt_lines(bt, (dep, comp, pout))
        br = [l for l in bt.split('\n') if l.startswith('RUN ')]
        be = [l for l in bt.split('\n') if l.startswith('EXPECT ')]
        self.assertEqual((len(runs), len(exps)), (494, 248))
        self.assertEqual([r.replace('V959__', 'V957__') for r in runs[:492]], br)
        self.assertEqual([e.replace('V959__', 'V957__') for e in exps[:247]], be)
        self.assertEqual(runs[492], dep)                                          # the -M line unchanged
        self.assertTrue(dep.endswith(' -M src/src/machdep/sparc/unix_startup.c'))
        self.assertEqual(runs[493], comp.replace('stage/P958p01__L2_183__unix_startup.o', 'stage/V959__S4_016__unix_startup.o'))
        self.assertNotEqual(runs[493], comp)
        self.assertEqual(exps[247], 'EXPECT V959__S4_016__unix_startup.o')
        with self.assertRaises(AssertionError):
            X.adopt_lines(bt.replace('V957__', 'V95X__'), (dep, comp, pout))
        with self.assertRaises(AssertionError):                                   # not the p01 probe output
            X.adopt_lines(bt, (dep, comp.replace('P958p01__', 'P958p02__'), 'P958p02__L2_183__unix_startup.o'))
        with self.assertRaises(AssertionError):                                   # another source
            X.adopt_pair(dep.replace('sparc/unix_startup.c', 'i386/unix_startup.c'), comp, pout)
        with self.assertRaises(AssertionError):
            X.adopt_pair(dep, comp.replace(' -c src/src/machdep/sparc/unix_startup.c ', ' -c src/src/machdep/i386/unix_startup.c '), pout)

    def test_accept_unit(self):
        S = {k: True for k in X.ACCEPT_KEYS}
        self.assertTrue(X.accept(S))
        for k in X.ACCEPT_KEYS:
            self.assertFalse(X.accept(dict(S, **{k: False})), k)
            self.assertFalse(X.accept({j: v for j, v in S.items() if j != k}), k)
        u = dict(supported=True, data=dict(ok=True), code_equal_probe=True, dep_equal=True, compile_stdout_equal=True, stderr_empty=True)
        self.assertTrue(X.unit_ok(u))
        for k in ('code_equal_probe', 'dep_equal', 'compile_stdout_equal', 'stderr_empty'):
            self.assertFalse(X.unit_ok(dict(u, **{k: False})), k)
        self.assertFalse(X.unit_ok(dict(u, supported=False)))
        self.assertFalse(X.unit_ok(dict(u, data=dict(ok=False))))                 # data content is required
        self.assertTrue(X.unit_ok(dict(u, file_equal_probe=False)))               # file identity is reported, not required (D273)

    def test_readme(self):
        self.assertEqual(len(X.TOK21), 21)
        self.assertEqual(len(set(X.TOK21)), 21)
        before = ['x%d' % i for i in range(61)]
        before[10] = ' '.join(X.TOK21)
        good = list(before)
        good[45] = before[45] + ' 가운데 구간의 `unix_startup` … `sparc/src/machdep/sparc/unix_startup.c` … `--plan 959` 부터 스테이징됩니다.'
        self.assertTrue(X.readme_sentence_ok(good, before))
        for extra in [' ' + t for t in X.TOK21] + [' `sparc/src/machdep/sparc/unix_startup.c`', ' `--plan 959`']:
            self.assertFalse(X.readme_sentence_ok(good[:45] + [good[45] + extra] + good[46:], before), extra)
        self.assertFalse(X.readme_sentence_ok(good[:44] + [good[44] + 'y'] + good[45:], before))
        self.assertFalse(X.readme_sentence_ok(good + [''], before))


if __name__ == '__main__':
    unittest.main(verbosity=2)
