#!/usr/bin/env python3
"""test_m4_sparc_ckd.py -- plan 951: tests of m4_sparc_ckd.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ckd as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_dump_line(self):
        os.chdir(ROOT)
        comp = X.p07_compile_line()
        w = comp.split()
        got = X.dump_line(comp, 'd01', X.REL).split()
        want = ['RUNIN', 'stage/d01']
        for i, x in enumerate(w[1:], 1):
            if w[i - 1] == '-imacros' or w[i - 1] == '-c':
                x = '@R/' + x
            elif w[i - 1] == '-o':
                x = '@R/stage/d01/in_cksum.o'
            elif x.startswith('-Isrc/'):
                x = '-I@R/src/' + x[len('-Isrc/'):]
            if x == '-g':
                want += ['-dr', '-dj', '-ds', '-dL', '-dt', '-df', '-dc', '-dS', '-dl', '-dg', '-dR', '-dJ', '-dd']
            want.append(x)
        self.assertEqual(got, want)
        self.assertIn('@R/src/src/machdep/i386/in_cksum.c', got)
        v = X.dump_line(comp, 'v01', 'src/m4probe951/v01/in_cksum.c').split()
        self.assertEqual(v[v.index('-c') + 1], '@R/src/src/m4probe951/v01/in_cksum.c')
        self.assertEqual(v[v.index('-o') + 1], '@R/stage/v01/in_cksum.o')
        for bad in (comp.replace(' -g ', ' -dr -g '), comp.replace(X.P07_OUT, 'stage/x.o'), comp.replace(' -Isrc/nextdev ', ' ')):
            with self.assertRaises(AssertionError):
                X.dump_line(bad, 'd01', X.REL)
        with self.assertRaises(AssertionError):
            X.dump_line(comp, 'd01', 'src/../x.c')

    def test_cmdfile_parses(self):
        os.chdir(ROOT)
        import kr_run
        p = os.path.join(ROOT, 'scratch/p951/_test_cmd.tmp')
        try:
            open(p, 'w').write('# t\n' + X.dump_line(X.p07_compile_line(), 'd01', X.REL) + '\nEXPECT d01/in_cksum.o\n')
            runs, exps = kr_run.parse_cmdfile(p)
        finally:
            os.remove(p)
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0][:3], ['RUNIN', 'stage/d01', '/bin/cc'])
        self.assertEqual(exps, ['d01/in_cksum.o'])

    def test_reloc_key(self):
        names = {2: '_x'}
        sn = {1: ('__TEXT', '__text')}
        a = dict(scattered=False, address=4, symbolnum=2, pcrel=False, length=2, extern=True, type=3)
        self.assertEqual(X.reloc_key(a, names, sn), ('N', 4, 3, False, 2, True, '_x'))
        b = dict(a, extern=False, symbolnum=1)
        self.assertEqual(X.reloc_key(b, names, sn), ('N', 4, 3, False, 2, False, ('sect', ('__TEXT', '__text'))))
        self.assertNotEqual(X.reloc_key(dict(a, pcrel=True), names, sn), X.reloc_key(a, names, sn))


    def test_variants(self):
        os.chdir(ROOT)
        base = open(X.P07_SRC).read()
        for v in X.BATCH['v01']:
            s = open(X.VSRC(v)).read()
            self.assertTrue(X.variant_ok(base, s, v), v)
            self.assertFalse(X.variant_ok(base, s, 'v09'))
            self.assertFalse(X.variant_ok(base, s + '/* plan 951 v09 */\n', v))
        self.assertFalse(X.variant_ok(base, base, 'v01'))
        self.assertFalse(X.variant_ok(base, base.replace('sum = 0;', 'sum = 1; /* plan 951 v01 */').replace('mlen = 0;', 'mlen = 1;')
                                      .replace('len--;', 'len -= 2;').replace('break;', 'return 0;'), 'v01'))
        for v in X.BATCH['v02']:
            s = open(X.VSRC(v)).read()
            self.assertTrue(X.variant_ok(base, s, v, X.LIMIT['v02']), v)
            self.assertEqual(X.variant_ok(base, s, v, X.LIMIT['v01']), v in ('v10', 'v12'), v)     # changed lines counted in plan 951: v09 12, v10 8, v11 12, v12 9
        runs, exps = X.batch_lines(X.p07_compile_line(), 'v01')
        self.assertEqual(exps, ['EXPECT v%02d/in_cksum.o' % i for i in range(1, 9)])
        for i, r in enumerate(runs, 1):
            w = r.split()
            self.assertEqual(w[:2], ['RUNIN', 'stage/v%02d' % i])
            self.assertEqual(w[w.index('-c') + 1], '@R/src/src/m4probe951/v%02d/in_cksum.c' % i)
            self.assertEqual(w[w.index('-o') + 1], '@R/stage/v%02d/in_cksum.o' % i)

if __name__ == '__main__':
    unittest.main(verbosity=2)
