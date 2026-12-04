#!/usr/bin/env python3
"""test_m4_sparc_zcd.py -- plan 970: tests of m4_sparc_zcd.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_zcd as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_dump_line(self):
        c = X.p06_compile_line()
        w = c.split()
        r = X.dump_line_z(c, 'd01', X.REL).split()
        self.assertEqual(r[:2], ['RUNIN', 'stage/d01'])
        self.assertEqual(len(r), len(w) + 1 + 13)
        self.assertEqual(r[r.index('-c') + 1], '@R/src/src/bsd/dev/sparc/zs_common.c')
        self.assertEqual(r[-2:], ['-o', '@R/stage/d01/zs_common.o'])
        self.assertEqual(r[r.index('-g') - 13:r.index('-g')], X.DFLAGS)
        self.assertEqual(sum(1 for x in r if x.startswith('-I@R/src/')), 11)
        rest = [x for x in r[2:] if '@R' not in x and x not in X.DFLAGS]
        self.assertEqual(rest, [x for x in w[1:] if not x.startswith(('src/', '-Isrc/', 'stage/'))])
        v = X.dump_line_z(c, 'v03', 'src/m4probe970/v03/zs_common.c').split()
        self.assertEqual((v[1], v[v.index('-c') + 1], v[-1]), ('stage/v03', '@R/src/src/m4probe970/v03/zs_common.c', '@R/stage/v03/zs_common.o'))
        for bad in (c.replace(' -c src/src/bsd/dev/sparc/zs_common.c ', ' -c src/src/bsd/dev/sparc/zsX.c '), c + ' -dr',
                    c.replace(' -g ', ' '), c.replace('RUN ', 'RUNX ')):
            with self.assertRaises(AssertionError):
                X.dump_line_z(bad, 'd01', X.REL)
        with self.assertRaises(AssertionError):
            X.dump_line_z(c, 'd01', 'src/../x.c')

    def test_function_text(self):
        d = ';; Function a\n(insn 1 0 2 (set a) -1 (nil) (nil))\n\n;; Function zslevel6intr\n(insn 1 0 2 (set b) -1 (nil) (nil))\n\n;; Function c\n(x)\n'
        t = X.function_text(d)
        self.assertTrue(t.startswith(';; Function zslevel6intr') and '(set b)' in t and '(set a)' not in t and ';; Function c' not in t)
        with self.assertRaises(AssertionError):
            X.function_text(d + ';; Function zslevel6intr\n')
        with self.assertRaises(AssertionError):
            X.function_text(';; Function a\n')

    def test_site(self):
        rec = lambda u, k, x: (u, k, '(%s %d 0 0 %s)' % (k, u, x))
        recs = [rec(1, 'call_insn', 'call zszread'), rec(2, 'insn', 'set x'), rec(3, 'insn', 'a'), rec(4, 'insn', 'b'),
                rec(5, 'insn', 'c'), rec(6, 'call_insn', 'call zszread'), rec(7, 'insn', 'compare (reg 1) (const_int 6)'),
                rec(8, 'insn', '(set (reg 2) (and:SI (reg 1) (const_int 6)))'), rec(9, 'insn', 'z')]
        self.assertEqual([u for u, k, x in X.site(recs)], [3, 4, 5, 6, 7, 8])      # the compare with 6 (uid 7) does not end the site
        self.assertIsNone(X.site(recs[:5]))                                          # one call only
        self.assertIsNone(X.site(recs[:7] + recs[8:]))                               # no and with 6: no silent window

    def test_variant_ok(self):
        b = open(X.P06_SRC).read()
        self.assertTrue(X.variant_ok_z(b, b, 'v00'))
        self.assertFalse(X.variant_ok_z(b, b + ' ', 'v00'))
        f0, f1, f2 = X.split_function(b)
        self.assertTrue(f1.startswith('zslevel6intr()\n{\n') and f2.startswith('\nvoid\nzsopinit('))
        one = f1.replace('\tint v;\n', '\tregister int v;\t/* plan 970 v01 */\n')
        self.assertTrue(X.variant_ok_z(b, f0 + one + f2, 'v01'))
        self.assertFalse(X.variant_ok_z(b, f0 + one + f2, 'v02'))                                 # wrong marker
        mo = f1.replace('\tint v;\n', '\tint v;\t/* plan 970 v01 */\n')
        self.assertFalse(X.variant_ok_z(b, f0 + mo + f2, 'v01'))                                  # marker only
        self.assertFalse(X.variant_ok_z(b, f0.replace('char\tzs_flags', 'u_char\tzs_flags') + one + f2, 'v01'))   # change outside
        self.assertFalse(X.variant_ok_z(b, f0 + one + f2.replace('zs->zs_ops = ops;', 'zs->zs_ops = 0;'), 'v01'))
        many = one.replace('\tn = 0;\n', '\tn = 0;\n' + 'x;\n' * 5)
        self.assertFalse(X.variant_ok_z(b, f0 + many + f2, 'v01'))                                # 7 changed lines
        self.assertTrue(X.variant_ok_z(b, f0 + one.replace('\tn = 0;\n', '\tn = 0;\n' + 'x;\n' * 4) + f2, 'v01'))   # 6
        self.assertFalse(X.variant_ok_z(b, f0 + one + one + f2, 'v01'))                           # two markers

    def test_batch(self):
        runs, exps = X.batch_lines(X.p06_compile_line(), 'v01')
        self.assertEqual(len(runs), 9)
        self.assertEqual(exps, ['EXPECT v%02d/zs_common.o' % i for i in range(9)])
        for i, l in enumerate(runs):
            w = l.split()
            v = 'v%02d' % i
            self.assertEqual((w[1], w[w.index('-c') + 1], w[-1]), ('stage/' + v, '@R/src/src/m4probe970/%s/zs_common.c' % v, '@R/stage/%s/zs_common.o' % v))
        b = open(X.P06_SRC).read()
        self.assertEqual(open(X.VSRC('v00')).read(), b)
        for v in X.BATCH['v01']:
            self.assertTrue(X.variant_ok_z(b, open(X.VSRC(v)).read(), v), v)

    def test_pins(self):
        X.p06_check()


if __name__ == '__main__':
    unittest.main(verbosity=2)
