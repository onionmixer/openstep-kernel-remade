#!/usr/bin/env python3
"""test_m4_sparc_libgcc2.py -- plan 937: tests of m4_sparc_libgcc2.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest, difflib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_libgcc2 as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
HEAD = ('/bin/cc -arch sparc -static -fwritable-strings -traditional-cpp -nostdinc -g -O2 -fno-omit-frame-pointer '
        '-DIN_GCC -DIN_LIBGCC2 -D__GCC_FLOAT_NOT_NEEDED')
INC = '-Isrc/gen -Isrc/gcc -Isrc/gcc/config -Isrc/nextdev -Isrc/nextdev/ansi'


def src():
    return open(os.path.join(ROOT, '01_resources/upstream/next-gcc-2.7.2/libgcc2.c'), 'rb').read().decode('latin1')


class Tst(unittest.TestCase):
    def test_variant(self):
        a, b = src().split('\n'), X.variant_text(src()).split('\n')
        self.assertEqual(len(b), len(a) + 1 - 6 + 2 - 4 + 2)
        ops = [(t, a[i1:i2], b[j1:j2]) for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if t != 'equal']
        # lines 155-160 -> two lines: the kept PRIVATE_EXTERN (line 159) is matched, so 155-158 become one line and 160 (#endif) goes
        self.assertEqual(ops, [('insert', [], [X.MARK]), ('replace', a[154:158], ['#if defined (L_negdi2)']), ('delete', a[159:160], []),
                               ('delete', a[428:432], []), ('insert', [], ['DItype __negdi2 ();']), ('insert', [], ['DItype __negdi2 ();'])])
        self.assertEqual(a[158], 'PRIVATE_EXTERN')
        self.assertEqual(b[b.index('#ifdef L_divdi3') + 1:b.index('#ifdef L_divdi3') + 3], ['UDItype __udivmoddi4 ();', 'DItype __negdi2 ();'])
        self.assertEqual(b[b.index('#ifdef L_moddi3') + 1:b.index('#ifdef L_moddi3') + 3], ['UDItype __udivmoddi4 ();', 'DItype __negdi2 ();'])
        self.assertNotIn('#define L_udivmoddi4', b)
        with self.assertRaises(AssertionError):                                   # a changed source line is refused
            X.variant_text(src().replace('static inline\n#else\nPRIVATE_EXTERN', 'static\n#else\nPRIVATE_EXTERN', 1))

    def test_lines(self):
        self.assertEqual(X.line('g', '__lshldi3'),
                         'RUN %s -D_ashldi3=_lshldi3 -DL_ashldi3 %s -c src/gcc/libgcc2.c -o stage/P937g__lshldi3.o' % (HEAD, INC))
        self.assertEqual(X.line('n', '__divdi3'), 'RUN %s -DNO_ASM -DL_divdi3 %s -c src/gcc/libgcc2-v937.c -o stage/P937n__divdi3.o' % (HEAD, INC))
        with self.assertRaises(AssertionError):
            X.out_name('m', '__divdi3')

    def test_order(self):
        u = X.plan_units()
        syms = ['__lshldi3', '__divdi3', '__moddi3', '__umoddi3', '__udivdi3']
        self.assertEqual([(v, s) for v, s, _ in u], [('g', s) for s in syms] + [('n', s) for s in syms])
        runs, exps = X.commands()
        self.assertEqual((len(runs), len(exps)), (20, 10))
        self.assertEqual(runs[0::2], [W.dep_line(c) for _, _, c in u])
        for a, b in zip(runs[1:10:2], runs[11:20:2]):
            self.assertEqual(b.replace(' -DNO_ASM', '').replace('stage/P937n__', 'stage/P937g__'), a)

    def test_symbols(self):
        self.assertEqual(X.want_symbols('__divdi3', ('__negdi2', '__udivmoddi4')),
                         [('__divdi3', 'SECT', '__text', True, 0), ('__negdi2', 'UNDF', None, True, 0), ('__udivmoddi4', 'UNDF', None, True, 0)])
        self.assertEqual(X.want_symbols('__lshldi3', ()), [('__lshldi3', 'SECT', '__text', True, 0)])
        a = [u[2] for u in X.UNITS]
        self.assertEqual(a, sorted(a))
        self.assertEqual(sum(u[3] for u in X.UNITS), 76 + 136 + 136 + 40 + 44)

    def test_original(self):
        os.chdir(ROOT)
        import m5_sparc_probe as P
        self.assertTrue(X.original_ok(P.OrigImg('sparc')))


if __name__ == '__main__':
    unittest.main(verbosity=2)
