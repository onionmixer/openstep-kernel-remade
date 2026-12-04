#!/usr/bin/env python3
"""test_m4_sparc_zcp.py -- plan 971: tests of m4_sparc_zcp.py (pure parts; negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_zcp as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_derive(self):
        p, v = open(X.P06[0]).read(), open(X.V05[0]).read()
        c = X.derive(p, v)
        self.assertEqual([l for l in c.split('\n') if l not in p.split('\n')], ['\tregister short v;'])
        self.assertEqual(len(c.split('\n')), len(p.split('\n')))
        with self.assertRaises(AssertionError):
            X.derive(p, v.replace('register short v;', 'short v;'))
        with self.assertRaises(AssertionError):
            X.derive(p.replace('\tint v;\n', '\tint v;\n\tint v;\n'), v)
        with self.assertRaises(AssertionError):
            X.derive(p, v.replace('\t/* plan 970 v05 */', ''))

    def test_rename(self):
        import m3_sparc_wide as W
        import m4_sparc_zcm as ZCM
        cl = ZCM.commands_from(open(W.G1X_CMD).read(), '06')
        (dep, comp), exps = X.rename(cl)
        self.assertEqual(dep, cl[0][0])
        a, b = cl[0][1].split(), comp.split()
        self.assertEqual([i for i in range(len(a)) if a[i] != b[i]], [len(a) - 1])
        self.assertEqual((b[-1], exps), ('stage/P971__Z1__zs_common.o', ['EXPECT P971__Z1__zs_common.o']))
        with self.assertRaises(AssertionError):
            X.rename(([dep, comp], exps))

    def test_debug_only_nso(self):
        a = [('x', 36, 1, 0, 0), ('src/a.c', 100, 1, 0, 0), ('y', 68, 1, 5, 8)]
        b = [('x', 36, 1, 0, 0), ('/p/a.c', 100, 1, 0, 0), ('y', 68, 1, 5, 8)]
        self.assertTrue(X.debug_only_nso(a, b, 'src/a.c', '/p/a.c'))
        self.assertFalse(X.debug_only_nso(a, a, 'src/a.c', '/p/a.c'))              # no difference at all
        self.assertFalse(X.debug_only_nso(a, b[:2], 'src/a.c', '/p/a.c'))          # length
        c = b[:2] + [('y', 68, 1, 6, 8)]
        self.assertFalse(X.debug_only_nso(a, c, 'src/a.c', '/p/a.c'))              # a line number differs
        d = [('x', 36, 1, 0, 0), ('/p/a.c', 132, 1, 0, 0), ('y', 68, 1, 5, 8)]
        self.assertFalse(X.debug_only_nso([a[0], ('src/a.c', 132, 1, 0, 0), a[2]], d, 'src/a.c', '/p/a.c'))   # not N_SO

    def test_pins(self):
        X.pins_check()
        X.base_check()


if __name__ == '__main__':
    unittest.main(verbosity=2)
