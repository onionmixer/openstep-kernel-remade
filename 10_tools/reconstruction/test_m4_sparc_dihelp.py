#!/usr/bin/env python3
"""test_m4_sparc_dihelp.py -- plan 938: tests of m4_sparc_dihelp.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_dihelp as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def syms_ok():
    return ([(n, 'SECT', '__text', True, a - 0xf000532c) for n, a, s in X.FUNCS] + [('_x', 'SECT', '__const', False, 0)]
            + [(u, 'UNDF', None, True, 0) for u in ('.udiv', '.umul', '.urem', '_ffs')])


def ob(text=2936, const=256, ta=2, ca=3, cpu=14, ft=1):
    return dict(filetype=ft, cputype=cpu, endian='big', sections=[dict(segname='__TEXT', sectname='__text', size=text, align=ta),
                                                                   dict(segname='__TEXT', sectname='__const', size=const, align=ca)])


class Tst(unittest.TestCase):
    def test_names(self):
        self.assertEqual((X.stage('01'), X.rid('03'), X.out('08')), ('08_build/runs/tools/m4p938-p01-stage', 'm4p938-sparc-p03', 'P938p08__dihelp.o'))
        for bad in ('00', '09', '1', 'p1'):
            with self.assertRaises(AssertionError):
                X.vid(bad)

    def test_line(self):
        os.chdir(ROOT)
        rc = open(os.path.join(X.BASE_RUN, 'run.cmd')).read().split('\n')
        c = X.kernel_line(rc, '02')
        self.assertEqual(c, rc[458].replace('src/src/machdep/i386/libc/strchr.c', 'src/src/machdep/i386/libc/dihelp.c')
                         .replace('stage/V935__L2_010__strchr.o', 'stage/P938p02__dihelp.o'))
        self.assertIn(' -imacros src/generated/meta_features.h ', c)
        self.assertTrue(c.endswith(' -g -O2 -fno-omit-frame-pointer -c src/src/machdep/i386/libc/dihelp.c -o stage/P938p02__dihelp.o'))
        runs, exps = X.commands('02')
        self.assertEqual(runs, [W.dep_line(c), c])
        self.assertEqual(exps, ['EXPECT P938p02__dihelp.o'])
        with self.assertRaises(AssertionError):
            X.kernel_line(rc[:458] + [rc[458].replace('strchr', 'strrchr')] + rc[459:], '02')

    def test_gates(self):
        s = syms_ok()
        self.assertTrue(all(X.gates(ob(), s).values()))
        self.assertFalse(X.gates(ob(ta=3), s)['sections_ok'])                     # stronger text alignment
        self.assertFalse(X.gates(ob(text=2940), s)['sections_ok'])
        self.assertFalse(X.gates(ob(cpu=7), s)['sparc_big_endian'])
        self.assertFalse(X.gates(ob(ft=2), s)['mh_object'])
        self.assertFalse(X.gates(ob(), s[:-1])['symbols_ok'])                      # an undefined name missing
        self.assertFalse(X.gates(ob(), s + [('_y', 'SECT', '__const', False, 8)])['symbols_ok'])
        moved = [(n, k, sc, e, v + 4 if n == '__muldi3' else v) for n, k, sc, e, v in s]
        self.assertFalse(X.gates(ob(), moved)['symbols_ok'])
        self.assertFalse(X.gates(ob(), s + [('__negdi2', 'ABS', None, True, 0)])['symbols_ok'])

    def test_sizes(self):
        fs = X.func_sizes(syms_ok())
        self.assertEqual([fs[n] for n, a, s in X.FUNCS[:-1]], [(a - 0xf000532c, s) for n, a, s in X.FUNCS[:-1]])
        self.assertEqual(fs['__ucmpdi2'], (0xf0005e60 - 0xf000532c, None))
        self.assertEqual(sum(s for n, a, s in X.FUNCS), 2936)

    def test_judge(self):
        g = dict(a=True)
        f = [dict(names=[n], section='__TEXT,__text', image_range=[a, a + s], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0) for n, a, s in X.FUNCS]
        l1 = dict(verdict='OBJECT_MATCH', reasons=[], functions=f + [dict(names=['_x'], section='__TEXT,__const')])
        self.assertEqual(X.judge(True, 'ok', g, l1, True)['status'], 'supported')
        self.assertEqual(X.judge(True, 'ok', g, l1, False)['status'], 'not supported')
        self.assertEqual(X.judge(True, 'ok', g, dict(l1, functions=f[:-1]), True)['status'], 'not supported')
        self.assertEqual(X.judge(True, 'ok', g, dict(l1, functions=[dict(f[0], verdict='DIFF', bytes=4)] + f[1:]), True)['status'], 'not supported')
        self.assertEqual(X.judge(True, 'ok', dict(a=False), l1, True)['status'], 'not supported (gate)')
        self.assertEqual(X.judge(True, 'compile failed', None, None, None)['status'], 'compile failed')
        self.assertEqual(X.judge(False, 'ok', g, l1, True)['status'], 'invalid')

    def test_base_original(self):
        os.chdir(ROOT)
        import m5_sparc_probe as P
        self.assertEqual(len(X.base_check()), len(X.src_entries(open(os.path.join(X.BASE_RUN, 'input.expected')).read())))
        self.assertTrue(X.original_ok(P.OrigImg('sparc')))


if __name__ == '__main__':
    unittest.main(verbosity=2)
