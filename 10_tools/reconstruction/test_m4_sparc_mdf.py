#!/usr/bin/env python3
"""test_m4_sparc_mdf.py -- plan 956: tests of m4_sparc_mdf.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_mdf as X
import m4_sparc_mde as MDE

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        g = open(MDE.W.G1X_CMD).read()
        r5, e5 = MDE.commands_from(g)
        runs, exps = X.commands_from(g, '01')
        self.assertEqual((len(runs), len(exps)), (8, 4))
        for k in range(4):                                       # the first four plan 955 units, outputs renamed
            self.assertEqual(runs[2 * k], r5[2 * k])
            o5 = e5[k].split()[1]
            self.assertEqual(runs[2 * k + 1], r5[2 * k + 1].replace('stage/' + o5, 'stage/' + o5.replace('P955__', 'P956p01__')))
            self.assertEqual(exps[k], e5[k].replace('P955__', 'P956p01__'))
        self.assertFalse(any('unix_startup' in l for l in runs + exps))
        for bad in ('00', '09', '1', 'x1'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_string_ok(self):
        self.assertTrue(X.string_ok('APM', None))
        self.assertTrue(X.string_ok('miniMonMachdep', b'\0' * 17))
        self.assertFalse(X.string_ok('miniMonMachdep', b'\0' * 16))
        self.assertFalse(X.string_ok('miniMonMachdep', b'\0' * 16 + b'a'))
        self.assertFalse(X.string_ok('miniMonMachdep', None))


if __name__ == '__main__':
    unittest.main(verbosity=2)
