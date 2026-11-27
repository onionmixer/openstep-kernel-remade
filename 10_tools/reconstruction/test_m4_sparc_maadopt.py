#!/usr/bin/env python3
"""test_m4_sparc_maadopt.py -- plan 946: tests of m4_sparc_maadopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_maadopt as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def base_and_probe():
    os.chdir(ROOT)
    return open(X.BASE_CMD).read(), X.probe_lines()


class Tst(unittest.TestCase):
    def test_lines(self):
        bt, (pr, pe) = base_and_probe()
        runs, exps = X.adopt_lines(bt, pr, pe)
        br = [l for l in bt.split('\n') if l.startswith('RUN ')]
        be = [l for l in bt.split('\n') if l.startswith('EXPECT ')]
        self.assertEqual((len(runs), len(exps)), (470, 236))
        self.assertEqual(runs[468], pr[0])
        self.assertEqual(runs[469], pr[1].replace('stage/P945p01__midasm.o', 'stage/V946__S4_004__midasm.o'))
        self.assertEqual(exps[235], 'EXPECT V946__S4_004__midasm.o')
        self.assertEqual(exps[234], 'EXPECT V946__S4_003__locore.o')                       # locore stays before midasm
        self.assertEqual([r.replace('V946__', 'V943__') for r in runs[:468]], br)
        self.assertEqual([e.replace('V946__', 'V943__') for e in exps[:235]], be)
        self.assertIn(' src/src/machdep/sparc/midasm.s ', runs[469] + ' ')

    def test_negative(self):
        bt, (pr, pe) = base_and_probe()
        with self.assertRaises(AssertionError):
            X.adopt_lines(bt.replace('V943__', 'V94X__'), pr, pe)
        L = bt.split('\n')
        i = [k for k, l in enumerate(L) if l == 'EXPECT V943__S4_003__locore.o'][0]
        with self.assertRaises(AssertionError):                                   # the last EXPECT missing
            X.adopt_lines('\n'.join(L[:i] + L[i + 1:]), pr, pe)
        with self.assertRaises(AssertionError):                                   # not the p02 output name
            X.adopt_lines(bt, [pr[0], pr[1].replace('P945p01__', 'P945p02__')], pe)
        with self.assertRaises(AssertionError):                                   # the -M line missing
            X.adopt_lines(bt, [pr[1], pr[1]], pe)

    def test_accept_readme(self):
        S = {k: True for k in X.ACCEPT_KEYS}
        self.assertTrue(X.accept(S))
        for k in X.ACCEPT_KEYS:
            self.assertFalse(X.accept(dict(S, **{k: False})), k)
        self.assertFalse(X.accept(dict(S, midasm_ok=None)))
        before = ['x%d' % i for i in range(61)]
        before[10] = 'sparc/src/machdep/i386/libc/ and `dihelp.c` and `sparclib.s`'
        before[45] = 'y `sparc/src/machdep/sparc/locore.s` `--plan 943`'
        good = list(before)
        good[45] = before[45] + ' 가운데 구간의 어셈블리 덩어리 … `sparc/src/machdep/sparc/midasm.s` … `--plan 946`'
        self.assertTrue(X.readme_sentence_ok(good, before))
        for extra in (' sparc/src/machdep/i386/libc/x', ' `dihelp.c`', ' `sparclib.s`', ' `sparc/src/machdep/sparc/locore.s`', ' `--plan 943`',
                      ' `sparc/src/machdep/sparc/midasm.s`', ' `--plan 946`'):
            self.assertFalse(X.readme_sentence_ok(good[:45] + [good[45] + extra] + good[46:], before), extra)
        moved = list(good)
        moved[44] += ' y'                                                         # another line changed
        self.assertFalse(X.readme_sentence_ok(moved, before))
        self.assertFalse(X.readme_sentence_ok(good + [''], before + ['']))
        self.assertFalse(X.readme_sentence_ok(good, ['y'] * 61))


if __name__ == '__main__':
    unittest.main(verbosity=2)
