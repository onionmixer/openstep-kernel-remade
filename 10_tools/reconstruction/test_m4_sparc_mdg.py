#!/usr/bin/env python3
"""test_m4_sparc_mdg.py -- plan 958: tests of m4_sparc_mdg.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_mdg as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/unix_startup.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        c = runs[1].split()
        self.assertEqual(len(c), len(x))
        self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
        self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]), ('sparc', '-O2', 'src/src/machdep/sparc/unix_startup.c', 'stage/P958p01__L2_183__unix_startup.o'))
        self.assertEqual(runs[0], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/unix_startup.c']))
        self.assertEqual(exps, ['EXPECT P958p01__L2_183__unix_startup.o'])
        for bad in ('00', '09'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)
        with self.assertRaises(AssertionError):
            X.commands_from(g.replace(' -c src/src/machdep/i386/unix_startup.c ', ' -c src/src/machdep/i386/unix_startupX.c '), '01')

    def test_data_check(self):
        orig = bytearray(224)
        for k, s in X.STRINGS:
            orig[k:k + len(s)] = s
        orig = bytes(orig)
        r = X.data_check(orig[:223], orig)
        self.assertTrue(r['ok'] and r['uncovered'] == 1 and r['uncovered_zero'])
        self.assertTrue(X.data_check(orig, orig)['ok'])
        self.assertFalse(X.data_check(orig[:200], orig)['ok'])                     # the last string cut
        bad = bytearray(orig[:223]); bad[30] ^= 1
        self.assertFalse(X.data_check(bytes(bad), orig)['ok'])
        bad = bytearray(orig[:223]); bad[2] = 1
        self.assertFalse(X.data_check(bytes(bad), orig)['ok'])                     # a variable not zero
        self.assertFalse(X.data_check(None, orig)['ok'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
