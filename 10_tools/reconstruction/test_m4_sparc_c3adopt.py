#!/usr/bin/env python3
"""test_m4_sparc_c3adopt.py -- plan 961: tests of m4_sparc_c3adopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_c3adopt as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_lines(self):
        runs, exps = X.lines_now()
        self.assertEqual((len(runs), len(exps)), (498, 250))
        base = open(X.BASE_CMD[0]).read().split('\n')
        br, be = [l for l in base if l.startswith('RUN ')], [l for l in base if l.startswith('EXPECT ')]
        for a, b in zip(br, runs[:494]):                       # only the -o word renamed
            wa, wb = a.split(), b.split()
            diff = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(len(wa), len(wb))
            self.assertEqual(diff, [wa.index('-o') + 1] if '-o' in wa else [])
            if diff:
                self.assertEqual(wb[diff[0]], wa[diff[0]].replace('stage/V959__', 'stage/V961__', 1))
        self.assertEqual(exps[:248], [l.replace('EXPECT V959__', 'EXPECT V961__', 1) for l in be])
        self.assertEqual(exps[248:], ['EXPECT V961__S4_017__EventShmemLock.o', 'EXPECT V961__S4_018__zsasm.o'])
        pr = [l for l in open('08_build/runs/tools/m4p960-sparc-p01.cmd').read().split('\n') if l.startswith('RUN ')]
        self.assertEqual(runs[494], pr[0])
        self.assertEqual(runs[496], pr[2])
        self.assertEqual(runs[495], pr[1].replace('stage/P960p01__EventShmemLock.o', 'stage/V961__S4_017__EventShmemLock.o'))
        self.assertEqual(runs[497], pr[3].replace('stage/P960p01__zsasm.o', 'stage/V961__S4_018__zsasm.o'))
        r, e = X.probe_lines()
        with self.assertRaises(AssertionError):
            X.adopt_lines(open(X.BASE_CMD[0]).read(), r[:3], e)
        with self.assertRaises(AssertionError):
            X.adopt_lines(open(X.BASE_CMD[0]).read(), r[:3] + [r[3].replace('src/src/machdep/sparc/zsasm.s', 'src/src/machdep/sparc/zs.s')], e)   # wrong probe source
        with self.assertRaises(AssertionError):
            X.adopt_lines(open(X.BASE_CMD[0]).read(), list(reversed(r)), e)

    def test_readme(self):
        before = ['x'] * 45 + ['line46 `--plan 959` 부터 스테이징됩니다.'] + ['y'] * 15
        before[0] = ' '.join(x for x in X.TOK23 if x != '`--plan 959`')            # `--plan 959` is in entry 46
        tail = ' 가운데 구간의 작은 어셈블리 조각 둘 ' + ' '.join(X.NEW3)
        good = list(before); good[45] = before[45] + tail
        self.assertTrue(X.readme_sentence_ok(good, before))
        bad = list(good); bad[45] = before[45] + tail + ' ' + X.NEW3[2]                    # --plan 961 twice
        self.assertFalse(X.readme_sentence_ok(bad, before))
        bad = list(good); bad[45] = before[45] + tail + ' ' + X.TOK23[-1]                  # an earlier token repeated
        self.assertFalse(X.readme_sentence_ok(bad, before))
        bad = list(good); bad[3] = 'z'
        self.assertFalse(X.readme_sentence_ok(bad, before))
        self.assertFalse(X.readme_sentence_ok(good + [''], before))
        bad = list(good); bad[45] = before[45] + ' ' + ' '.join(X.NEW3)
        self.assertFalse(X.readme_sentence_ok(bad, before))

    def test_unit_accept(self):
        u = dict(supported=True, probe_file_equal=True, logs_equal_probe=True, cmd_status=['0', '0'])
        self.assertTrue(X.unit_ok(u))
        for k, v in (('supported', False), ('probe_file_equal', False), ('logs_equal_probe', False), ('cmd_status', ['0', '1']), ('cmd_status', None)):
            self.assertFalse(X.unit_ok(dict(u, **{k: v})), k)
        S = {k: True for k in X.ACCEPT_KEYS}
        self.assertTrue(X.accept(S))
        for k in X.ACCEPT_KEYS:
            self.assertFalse(X.accept(dict(S, **{k: False})), k)
            self.assertFalse(X.accept(dict(S, **{k: 1})), k)

    def test_constants(self):
        self.assertEqual(X.OUTNAME, {'EventShmemLock': 'V961__S4_017__EventShmemLock.o', 'zsasm': 'V961__S4_018__zsasm.o'})
        self.assertEqual(X.REL, {'EventShmemLock': 'src/bsd/dev/sparc/EventShmemLock.s', 'zsasm': 'src/machdep/sparc/zsasm.s'})
        self.assertEqual(len(X.TOK23), 23)
        self.assertEqual(len(set(X.TOK23) | set(X.NEW3)), 26)


if __name__ == '__main__':
    unittest.main(verbosity=2)
