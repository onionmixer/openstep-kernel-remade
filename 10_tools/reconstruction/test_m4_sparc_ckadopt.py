#!/usr/bin/env python3
"""test_m4_sparc_ckadopt.py -- plan 953: tests of m4_sparc_ckadopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ckadopt as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        bt = open(X.BASE_CMD[0]).read()
        dep, comp = X.probe_lines()
        runs, exps = X.adopt_lines(bt, dep, comp)
        br = [l for l in bt.split('\n') if l.startswith('RUN ')]
        be = [l for l in bt.split('\n') if l.startswith('EXPECT ')]
        self.assertEqual((len(runs), len(exps)), (484, 243))
        self.assertEqual([r.replace('V953__', 'V950__') for r in runs[:482]], br)
        self.assertEqual([e.replace('V953__', 'V950__') for e in exps[:242]], be)
        self.assertEqual(runs[482], dep)
        self.assertEqual(runs[483], comp.replace('stage/P952__L2_177__in_cksum.o', 'stage/V953__S4_011__in_cksum.o'))
        self.assertEqual(exps[242], 'EXPECT V953__S4_011__in_cksum.o')
        self.assertIn(' -c src/src/machdep/i386/in_cksum.c ', runs[483])
        with self.assertRaises(AssertionError):
            X.adopt_lines(bt.replace('V950__', 'V95X__'), dep, comp)
        with self.assertRaises(AssertionError):
            X.adopt_lines(bt, dep, comp.replace('P952__', 'P951__'))
        with self.assertRaises(AssertionError):
            X.adopt_lines(bt, dep.replace('in_cksum.c', 'mem.c'), comp)

    def test_comment_only(self):
        os.chdir(ROOT)
        a = open(X.V10[0]).read()
        b = open(X.CAND[0]).read()
        self.assertEqual(X.comment_only(a, b), [1, 43])
        self.assertEqual(X.comment_only(a, a), [])
        self.assertIsNone(X.comment_only(a, b.replace('mlen >> 1);', 'mlen >> 2);', 1)))          # code changed
        self.assertIsNone(X.comment_only(a, b + '\n'))                                               # a line added
        self.assertIsNone(X.comment_only(a, a.replace('extern int ocsum();', '/* x */ extern int ocsum();')))   # code moved after a comment

    def test_accept_readme(self):
        S = {k: True for k in X.ACCEPT_KEYS}
        self.assertTrue(X.accept(S))
        for k in X.ACCEPT_KEYS:
            self.assertFalse(X.accept(dict(S, **{k: False})), k)
        before = ['x%d' % i for i in range(61)]
        before[10] = ' '.join(X.TOK14)
        good = list(before)
        good[45] = before[45] + ' 같은 가운데 구간의 `in_cksum` … `sparc/src/machdep/i386/in_cksum.c` … `--plan 953`'
        self.assertTrue(X.readme_sentence_ok(good, before))
        for extra in [' ' + t for t in X.TOK14] + [' `sparc/src/machdep/i386/in_cksum.c`', ' `--plan 953`']:
            self.assertFalse(X.readme_sentence_ok(good[:45] + [good[45] + extra] + good[46:], before), extra)
        moved = list(good)
        moved[44] += ' y'
        self.assertFalse(X.readme_sentence_ok(moved, before))


if __name__ == '__main__':
    unittest.main(verbosity=2)
