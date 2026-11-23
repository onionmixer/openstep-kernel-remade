#!/usr/bin/env python3
"""test_m4_sparc_ftadopt.py -- plan 941: tests of m4_sparc_ftadopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ftadopt as X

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
        self.assertEqual((len(runs), len(exps)), (466, 234))
        self.assertEqual(runs[464], pr[0])
        self.assertEqual(runs[465], pr[1].replace('stage/P940p01__sparclib.o', 'stage/V941__S4_002__sparclib.o'))
        self.assertEqual(exps[233], 'EXPECT V941__S4_002__sparclib.o')
        self.assertEqual([r.replace('V941__', 'V939__') for r in runs[:464]], br)
        self.assertEqual([e.replace('V941__', 'V939__') for e in exps[:233]], be)

    def test_negative(self):
        bt, (pr, pe) = base_and_probe()
        with self.assertRaises(AssertionError):
            X.adopt_lines(bt.replace('V939__', 'V93X__'), pr, pe)
        L = bt.split('\n')
        i = [k for k, l in enumerate(L) if l == 'EXPECT V939__L2_016__strncat.o'][0]
        with self.assertRaises(AssertionError):                                   # the last EXPECT missing
            X.adopt_lines('\n'.join(L[:i] + L[i + 1:]), pr, pe)
        with self.assertRaises(AssertionError):                                   # not the p01 output name
            X.adopt_lines(bt, [pr[0], pr[1].replace('P940p01__', 'P940p02__')], pe)

    def test_accept_readme(self):
        S = {k: True for k in X.ACCEPT_KEYS}
        self.assertTrue(X.accept(S))
        for k in X.ACCEPT_KEYS:
            self.assertFalse(X.accept(dict(S, **{k: False})), k)
        before = ['x%d' % i for i in range(61)]
        before[10] = 'sparc/src/machdep/i386/libc/ and `dihelp.c`'
        good = list(before)
        good[45] = before[45] + ' 앞 구간 꼬리 … `sparclib.s` … `--plan 941`'
        self.assertTrue(X.readme_sentence_ok(good, before))
        bad = list(good)
        bad[45] += ' sparc/src/machdep/i386/libc/sparclib.s'                       # the libc directory a second time
        self.assertFalse(X.readme_sentence_ok(bad, before))
        bad2 = list(good)
        bad2[45] += ' `dihelp.c`'                                                 # dihelp.c a second time
        self.assertFalse(X.readme_sentence_ok(bad2, before))
        self.assertFalse(X.readme_sentence_ok(good, ['y'] * 61))


if __name__ == '__main__':
    unittest.main(verbosity=2)
