#!/usr/bin/env python3
"""test_m4_sparc_mdadopt.py -- plan 948: tests of m4_sparc_mdadopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_mdadopt as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        bt = open(X.BASE_CMD).read()
        pr = X.probe_lines()
        runs, exps = X.adopt_lines(bt, {u: v[:3] for u, v in pr.items()})
        br = [l for l in bt.split('\n') if l.startswith('RUN ')]
        be = [l for l in bt.split('\n') if l.startswith('EXPECT ')]
        self.assertEqual((len(runs), len(exps)), (474, 238))
        self.assertEqual([r.replace('V948__', 'V946__') for r in runs[:470]], br)
        self.assertEqual([e.replace('V948__', 'V946__') for e in exps[:236]], be)
        self.assertEqual(exps[236:], ['EXPECT V948__S4_005__checksum_16.o', 'EXPECT V948__S4_006__ufs_machdep.o'])
        self.assertEqual(runs[470], pr['checksum_16'][0])
        self.assertEqual(runs[471], pr['checksum_16'][1].replace('stage/P947x__L2_026__checksum_16.o', 'stage/V948__S4_005__checksum_16.o'))
        self.assertEqual(runs[473], pr['ufs_machdep'][1].replace('stage/P947x__L2_165__ufs_machdep.o', 'stage/V948__S4_006__ufs_machdep.o'))
        self.assertIn(' -c src/src/machdep/i386/checksum_16.c ', runs[471])
        with self.assertRaises(AssertionError):
            X.adopt_lines(bt.replace('V946__', 'V94X__'), {u: v[:3] for u, v in pr.items()})
        bad = dict({u: v[:3] for u, v in pr.items()})
        bad['ufs_machdep'] = (bad['ufs_machdep'][0], bad['ufs_machdep'][1], 'P947m__L2_165__ufs_machdep.o')
        with self.assertRaises(AssertionError):                                   # not the x probe output
            X.adopt_lines(bt, bad)

    def test_path_only(self):
        old = b'xx' + b'src/m68k/a.c' + b'yy' + b'src/m68k/a.c'
        new = b'xx' + b'src/i386/a.c' + b'yy' + b'src/i386/a.c'
        self.assertTrue(X.path_only_diff(new, old, b'src/m68k/a.c', b'src/i386/a.c'))
        self.assertFalse(X.path_only_diff(new[:-1] + b'd', old, b'src/m68k/a.c', b'src/i386/a.c'))          # a byte outside... inside but wrong
        self.assertFalse(X.path_only_diff(b'zx' + new[2:], old, b'src/m68k/a.c', b'src/i386/a.c'))        # a byte outside the path
        self.assertFalse(X.path_only_diff(new + b'!', old, b'src/m68k/a.c', b'src/i386/a.c'))             # length
        self.assertFalse(X.path_only_diff(old, old, b'src/m68k/a.c', b'src/sparc/a.c'))                    # path lengths differ
        self.assertFalse(X.path_only_diff(old, old, b'q', b'q'))

    def test_accept_readme(self):
        S = {k: True for k in X.ACCEPT_KEYS}
        self.assertTrue(X.accept(S))
        for k in X.ACCEPT_KEYS:
            self.assertFalse(X.accept(dict(S, **{k: False})), k)
        before = ['x%d' % i for i in range(61)]
        before[10] = ' '.join(X.TOK7)
        good = list(before)
        good[45] = before[45] + ' 가운데 구간의 `checksum_16` 은 … `sparc/src/machdep/i386/checksum_16.c` … `--plan 948`'
        self.assertTrue(X.readme_sentence_ok(good, before))
        for extra in [' ' + t for t in X.TOK7] + [' `sparc/src/machdep/i386/checksum_16.c`', ' `--plan 948`']:
            self.assertFalse(X.readme_sentence_ok(good[:45] + [good[45] + extra] + good[46:], before), extra)
        moved = list(good)
        moved[44] += ' y'
        self.assertFalse(X.readme_sentence_ok(moved, before))


if __name__ == '__main__':
    unittest.main(verbosity=2)
