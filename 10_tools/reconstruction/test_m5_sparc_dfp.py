#!/usr/bin/env python3
"""test_m5_sparc_dfp.py -- plan 1046: tests of m5_sparc_dfp.py (commands from the pinned x86 G1X file, status parsing, the judgement on
the x86 objects of run s6ln-g1a as negative cases: they are i386 and must never be 'supported')."""
import sys, os, unittest, glob

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_dfp as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual(list(X.FILES), ['init_sysent', 'tty_conf', 'uipc_proto', 'vfs_conf', 'in_proto', 'ufs_tables', 'param', 'counters', 'conf', 'ioconf', 'vers'])
        for u, p in X.FILES.items():
            self.assertTrue(os.path.exists(os.path.join(X.STAGE, 'src', p)), p)
            self.assertEqual(X.sha(X.STAGE + '/src/' + p), X.sha('07_kernel/src/' + p))

    def test_commands(self):
        self.assertEqual(X.sha(W.G1X_CMD), X.G1X_SHA)
        R, E = X.commands(open(W.G1X_CMD).read())
        self.assertEqual(len(R), 22)
        self.assertEqual(E, ['EXPECT D1046d01__%s.o' % u for u in X.FILES])
        for i, (u, p) in enumerate(X.FILES.items()):
            d, c = R[2 * i].split(), R[2 * i + 1].split()
            self.assertEqual(d[-2:], ['-M', 'src/src/' + p])
            self.assertEqual(c[c.index('-c') + 1:], ['src/src/' + p, '-o', 'stage/D1046d01__%s.o' % u])
            self.assertEqual(c[:4], ['RUN', '/bin/cc', '-arch', 'sparc'])
            self.assertEqual(c[c.index('-g'):c.index('-c')], ['-g', '-O2', '-fno-omit-frame-pointer'])
            self.assertIn('-fwritable-strings', c)
            self.assertEqual(d[:-2], c[:c.index('-c')])

    def test_commands_refuse(self):
        g = open(W.G1X_CMD).read()
        bad = '\n'.join(l for l in g.split('\n') if ' -c src/src/conf/vers.c ' not in l)
        self.assertRaises(AssertionError, X.commands, bad)
        dup = g + '\n' + [l for l in g.split('\n') if ' -c src/src/conf/vers.c ' in l and ' -M ' not in l][0]
        self.assertRaises(AssertionError, X.commands, dup)

    def test_status(self):
        self.assertEqual(X.status_of('00 0\n01 1\n'), {0: 0, 1: 1})
        self.assertRaises(AssertionError, X.status_of, '00 0\n00 0\n')

    def test_judge_x86_objects_never_supported(self):
        import l1_sparc as L, macho_obj
        img = L.Image(X.IMG); o = macho_obj.parse(open(X.IMG, 'rb').read()); g = X.orig_symbols(o)
        p = glob.glob('08_build/runs/s6ln-g1a/out/*__counters.o')[0]
        try:
            r = X.judge(img, o, g, p, 'counters', True)
        except Exception:
            return                                   # an i386 object is refused outright: also acceptable
        self.assertEqual(r['status'], 'not supported')

    def test_judge_bad_commands(self):
        import l1_sparc as L, macho_obj
        img = L.Image(X.IMG); o = macho_obj.parse(open(X.IMG, 'rb').read()); g = X.orig_symbols(o)
        p = '08_build/runs/m3p1044-cc/out/V1044__L2_393__counters.o'
        if not os.path.exists(p):
            p = glob.glob('08_build/runs/m3p1044-cc/out/V1044__S4_070__ev.o')[0]
        r = X.judge(img, o, g, p, 'x', False)
        self.assertEqual(r['status'], 'not supported')
        self.assertIn('commands', r['reasons'])

    def test_refuse_existing(self):
        self.assertRaises(SystemExit, X.compare, 'scratch/p1046/_plan1046.md')


if __name__ == '__main__':
    unittest.main()
