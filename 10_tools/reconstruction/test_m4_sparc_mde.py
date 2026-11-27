#!/usr/bin/env python3
"""test_m4_sparc_mde.py -- plan 955: tests of m4_sparc_mde.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_mde as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        g = open(W.G1X_CMD).read()
        G = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
        runs, exps = X.commands_from(g)
        self.assertEqual(len(runs), 10)
        for j, (unit, src, xsrc, h, funcs) in enumerate(X.UNITS):
            x = [l for l in G if ' -c src/src/%s ' % xsrc in l][0].split()
            c = runs[2 * j + 1].split()
            self.assertEqual(c[:3] + c[4:35] + c[36:c.index('-c')], x[:3] + x[4:35] + x[36:x.index('-c')])
            self.assertEqual((x[3], x[35], c[3], c[35], c[c.index('-c') + 1]), ('i386', '-O3', 'sparc', '-O2', 'src/src/' + src))   # D183: -O3 -> -O2
            self.assertEqual(c[-1], 'stage/P955__%s__%s.o' % (x[-1][len('stage/'):].split('__')[0], unit))
            self.assertEqual(runs[2 * j], W.dep_line(runs[2 * j + 1]))
            self.assertEqual(exps[j], 'EXPECT ' + c[-1][len('stage/'):])
        with self.assertRaises(AssertionError):                          # a paired x86 file missing
            X.commands_from(g.replace(' -c src/src/machdep/i386/APM_i386.c ', ' -c src/src/machdep/i386/APM_x.c '))
        bad = [l for l in G if ' -c src/src/machdep/i386/unix_startup.c ' in l][0]
        with self.assertRaises(AssertionError):                          # the output key changed
            X.unit_line(bad.replace('__unix_startup.o', '__other.o'), 'machdep/i386/unix_startup.c', 'machdep/i386/unix_startup.c', 'unix_startup')
        with self.assertRaises(AssertionError):                          # an extra flag
            X.unit_line(bad.replace(' -static ', ' -static -DX '), 'machdep/i386/unix_startup.c', 'machdep/i386/unix_startup.c', 'unix_startup')

    def test_outputs_map(self):
        self.assertEqual(X.outputs_map(['EXPECT a.o', 'EXPECT b.o']), {1: 'a.o', 3: 'b.o'})


if __name__ == '__main__':
    unittest.main(verbosity=2)
