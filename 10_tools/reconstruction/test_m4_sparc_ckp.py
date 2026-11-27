#!/usr/bin/env python3
"""test_m4_sparc_ckp.py -- plan 952: tests of m4_sparc_ckp.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ckp as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        t = open(X.P07_CMD[0]).read()
        R = [l for l in t.split('\n') if l.startswith('RUN ')]
        runs, exps = X.probe_lines(t)
        self.assertEqual(runs[0], R[4])
        self.assertEqual(runs[1], R[5].replace('stage/P949p07__L2_177__in_cksum.o', 'stage/P952__L2_177__in_cksum.o'))
        self.assertEqual(exps, ['EXPECT P952__L2_177__in_cksum.o'])
        self.assertIn(' -c src/src/machdep/i386/in_cksum.c ', runs[1])
        self.assertIn(' -Isrc/components/driverkit-1 ', runs[1])
        for bad in (t.replace('in_cksum.c -o stage/P949p07', 'in_cksum.c -o stage/P949p0X'), t.replace(' -M src/src/machdep/i386/in_cksum.c', ' -M src/src/machdep/i386/mem.c', 1),
                    t.replace('RUN ', 'RUN  ', 1) + 'RUN /bin/cc x\n'):
            with self.assertRaises(AssertionError):
                X.probe_lines(bad)

    def test_debug_only_nso(self):
        a = [('p/x.c', 100, 1, 0, 0), ('int:t1', 128, 0, 0, 0), ('', 100, 1, 0, 408)]
        b = [('q/x.c', 100, 1, 0, 0)] + a[1:]
        self.assertTrue(X.debug_only_nso(a, b, 'p/x.c', 'q/x.c'))
        self.assertFalse(X.debug_only_nso(a, a, 'p/x.c', 'p/x.c'))                       # no difference at all: not the expected shape
        self.assertFalse(X.debug_only_nso(a, b, 'p/x.c', 'r/x.c'))
        self.assertFalse(X.debug_only_nso(a, b[:2], 'p/x.c', 'q/x.c'))
        c = [b[0], ('int:t1', 128, 0, 0, 4), b[2]]                                       # a value differs
        self.assertFalse(X.debug_only_nso(a, c, 'p/x.c', 'q/x.c'))
        d = [('q/x.c', 100, 1, 0, 4)] + a[1:]                                            # the N_SO value differs
        self.assertFalse(X.debug_only_nso(a, d, 'p/x.c', 'q/x.c'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
