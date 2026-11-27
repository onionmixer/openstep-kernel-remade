#!/usr/bin/env python3
"""test_m4_sparc_md4adopt.py -- plan 950: tests of m4_sparc_md4adopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_md4adopt as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        bt = open(X.BASE_CMD).read()
        pr = X.probe_lines()
        runs, exps = X.adopt_lines(bt, {u: v[:3] for u, v in pr.items()})
        br = [l for l in bt.split('\n') if l.startswith('RUN ')]
        be = [l for l in bt.split('\n') if l.startswith('EXPECT ')]
        self.assertEqual((len(runs), len(exps)), (482, 242))
        self.assertEqual([r.replace('V950__', 'V948__') for r in runs[:474]], br)
        self.assertEqual([e.replace('V950__', 'V948__') for e in exps[:238]], be)
        self.assertEqual(exps[238:], ['EXPECT V950__S4_007__kern_machdep.o', 'EXPECT V950__S4_008__vm_machdep.o', 'EXPECT V950__S4_009__mem.o', 'EXPECT V950__S4_010__cons.o'])
        for j, (u, k) in enumerate(X.UNITS):
            self.assertEqual(runs[474 + 2 * j], pr[u][0])
            self.assertEqual(runs[475 + 2 * j], pr[u][1].replace('stage/' + pr[u][2], 'stage/V950__%s__%s.o' % (k, u)))
            self.assertIn(' -c src/src/machdep/i386/%s.c ' % u, runs[475 + 2 * j])
        with self.assertRaises(AssertionError):
            X.adopt_lines(bt.replace('V948__', 'V94X__'), {u: v[:3] for u, v in pr.items()})
        bad = {u: v[:3] for u, v in pr.items()}
        bad['mem'] = (bad['mem'][0], bad['mem'][1], 'P949p07__L2_176__mem.o')
        with self.assertRaises(AssertionError):                                   # not the p08 probe output
            X.adopt_lines(bt, bad)

    def test_accept_readme(self):
        S = {k: True for k in X.ACCEPT_KEYS}
        self.assertTrue(X.accept(S))
        for k in X.ACCEPT_KEYS:
            self.assertFalse(X.accept(dict(S, **{k: False})), k)
        before = ['x%d' % i for i in range(61)]
        before[10] = ' '.join(X.TOK9)
        good = list(before)
        good[45] = before[45] + ' 같은 가운데 구간의 `kern_machdep` … ' + ' '.join('`sparc/src/machdep/i386/%s.c`' % u for u, k in X.UNITS) + ' `--plan 950`'
        self.assertTrue(X.readme_sentence_ok(good, before))
        for extra in [' ' + t for t in X.TOK9] + [' `sparc/src/machdep/i386/cons.c`', ' `--plan 950`']:
            self.assertFalse(X.readme_sentence_ok(good[:45] + [good[45] + extra] + good[46:], before), extra)
        moved = list(good)
        moved[44] += ' y'
        self.assertFalse(X.readme_sentence_ok(moved, before))


if __name__ == '__main__':
    unittest.main(verbosity=2)
