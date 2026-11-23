#!/usr/bin/env python3
"""test_m4_sparc_dihadopt.py -- plan 939: tests of m4_sparc_dihadopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_dihadopt as X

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
        self.assertEqual((len(runs), len(exps)), (464, 233))
        self.assertEqual(runs[458], pr[0])
        self.assertEqual(runs[459], pr[1].replace('stage/P938p06__dihelp.o', 'stage/V939__S4_001__dihelp.o'))
        self.assertEqual(exps[230], 'EXPECT V939__S4_001__dihelp.o')
        self.assertEqual([r.replace('V939__', 'V935__') for r in runs[:458] + runs[460:]], br)
        self.assertEqual([e.replace('V939__', 'V935__') for e in exps[:230] + exps[231:]], be)
        self.assertTrue(runs[457].endswith('V939__L2_010__strchr.o') and runs[461].endswith('V939__L2_008__memchr.o'))

    def test_negative(self):
        bt, (pr, pe) = base_and_probe()
        with self.assertRaises(AssertionError):                                   # the base prefix wrong
            X.adopt_lines(bt.replace('V935__', 'V93X__'), pr, pe)
        L = bt.split('\n')
        i = [k for k, l in enumerate(L) if l.startswith('EXPECT V935__L2_010__strchr.o')][0]
        with self.assertRaises(AssertionError):                                   # an EXPECT missing
            X.adopt_lines('\n'.join(L[:i] + L[i + 1:]), pr, pe)
        sw = list(L)
        j = [k for k, l in enumerate(sw) if l.endswith('-o stage/V935__L2_010__strchr.o')][0]
        sw[j], sw[j + 2] = sw[j + 2], sw[j]                                         # strchr and memchr compile lines swapped
        with self.assertRaises(AssertionError):
            X.adopt_lines('\n'.join(sw), pr, pe)
        with self.assertRaises(AssertionError):                                   # the probe output name not the p06 one
            X.adopt_lines(bt, [pr[0], pr[1].replace('P938p06__', 'P938p05__')], pe)

    def test_index(self):
        self.assertEqual([X.old_index(k) for k in (0, 457, 458, 459, 460, 463)], [0, 457, None, None, 458, 461])
        m = [X.old_index(k) for k in range(464) if X.old_index(k) is not None]
        self.assertEqual(m, list(range(462)))
        with self.assertRaises(AssertionError):
            X.old_index(464)

    def test_accept_readme(self):
        S = {k: True for k in X.ACCEPT_KEYS}
        self.assertTrue(X.accept(S))
        for k in X.ACCEPT_KEYS:
            self.assertFalse(X.accept(dict(S, **{k: False})), k)
        before = ['x%d' % i for i in range(61)]
        good = list(before)
        good[45] = before[45] + ' 64 비트 도우미 열넷 … 같은 디렉터리의 `dihelp.c` … `--plan 939` ' + 'sparc/src/machdep/i386/libc/'
        self.assertTrue(X.readme_sentence_ok(good, before))
        bad = list(good)
        bad[45] = bad[45] + ' sparc/src/machdep/i386/libc/dihelp.c'                # the libc directory a second time
        self.assertFalse(X.readme_sentence_ok(bad, before))
        bad2 = list(good)
        bad2[10] = 'changed'
        self.assertFalse(X.readme_sentence_ok(bad2, before))
        self.assertFalse(X.readme_sentence_ok(good + [''], before))


if __name__ == '__main__':
    unittest.main(verbosity=2)
