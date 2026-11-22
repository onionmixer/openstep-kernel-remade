#!/usr/bin/env python3
"""test_m4_sparc_libgcc.py -- plan 936: synthetic tests of m4_sparc_libgcc.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_libgcc as G
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
HEAD = '/bin/cc -arch sparc -static -fwritable-strings -traditional-cpp -nostdinc -g -O2 -fno-omit-frame-pointer'
INC = '-Isrc/gen -Isrc/gcc -Isrc/gcc/config -Isrc/nextdev -Isrc/nextdev/ansi'


def ob(*secs):
    return dict(filetype=1, sections=[dict(segname=a, sectname=b, size=c) for a, b, c in secs])


class Tst(unittest.TestCase):
    def test_lines(self):
        self.assertEqual(G.g_line('g', 'negdi2', '__negdi2'),
                         'RUN %s -DIN_GCC -DIN_LIBGCC2 -D__GCC_FLOAT_NOT_NEEDED -DL_negdi2 %s -c src/gcc/libgcc2.c -o stage/P936g__negdi2.o' % (HEAD, INC))
        self.assertEqual(G.g_line('n', 'udivmoddi4', '__udivmoddi4'),
                         'RUN %s -DIN_GCC -DIN_LIBGCC2 -D__GCC_FLOAT_NOT_NEEDED -DNO_ASM -DL_udivmoddi4 %s -c src/gcc/libgcc2.c -o stage/P936n__udivmoddi4.o'
                         % (HEAD, INC))
        self.assertEqual(G.m_line('lshldi3', '__lshldi3'), 'RUN %s -Isrc -c src/machdep/m68k/lshldi3.c -o stage/P936m__lshldi3.o' % HEAD)
        with self.assertRaises(AssertionError):
            G.g_line('m', 'negdi2', '__negdi2')
        with self.assertRaises(AssertionError):
            G.out_name('g', '_x')

    def test_order(self):
        u = G.plan_units()
        secs = [s for s, sec, *_ in G.UNITS if sec]
        self.assertEqual(len(secs), 13)
        self.assertNotIn('__lshldi3', secs)
        self.assertEqual([(v, s) for v, s, _ in u], [('g', s) for s in secs] + [('n', s) for s in secs]
                         + [('m', s) for s in ('__ashldi3', '__lshldi3', '__lshrdi3', '__udivdi3', '__umoddi3')])
        runs, exps = G.commands()
        self.assertEqual((len(runs), len(exps)), (62, 31))
        self.assertEqual(runs[0::2], [W.dep_line(c) for _, _, c in u])
        self.assertEqual(runs[1::2], [c for _, _, c in u])
        for a, b in zip(runs[1:26:2], runs[27:52:2]):                       # n = g + -DNO_ASM, output prefix n
            self.assertEqual(b.replace(' -DNO_ASM', '').replace('stage/P936n__', 'stage/P936g__'), a)
            self.assertEqual(b.count('-DNO_ASM'), 1)

    def test_gen(self):
        t = G.GEN['tm.h'].split('\n')
        self.assertEqual([l for l in t if l.startswith('#')], ['#define BITS_PER_UNIT 8', '#define WORDS_BIG_ENDIAN 1', '#include "next/nextstep.def"'])
        c = [l for l in G.GEN['tconfig.h'].split('\n') if l.startswith('#')]
        self.assertEqual(c, ['#define HOST_BITS_PER_CHAR 8', '#define HOST_BITS_PER_SHORT 16', '#define HOST_BITS_PER_INT 32', '#define HOST_BITS_PER_LONG 32',
                             '#define HOST_BITS_PER_LONGLONG 64', '#include "tm.h"'])

    def test_deps(self):
        t = 'libgcc2.o: src/gcc/libgcc2.c src/gen/tconfig.h \\\n  src/gen/tm.h src/gcc/config/next/nextstep.def\n'
        self.assertEqual(G.dep_paths(t), ['src/gcc/libgcc2.c', 'src/gen/tconfig.h', 'src/gen/tm.h', 'src/gcc/config/next/nextstep.def'])
        st = {'gcc/libgcc2.c': 1, 'gen/tconfig.h': 1, 'gen/tm.h': 1, 'gcc/config/next/nextstep.def': 1}
        self.assertTrue(G.deps_in_stage(t, st))
        self.assertFalse(G.deps_in_stage(t + ' /NextDeveloper/Headers/ansi/stddef.h\n', st))
        self.assertFalse(G.deps_in_stage(t, {k: 1 for k in list(st)[:-1]}))
        self.assertFalse(G.deps_in_stage('', st))

    def test_integrity_shape(self):
        T, C = ('__TEXT', '__text', 40), ('__TEXT', '__const', 256)
        s1 = [('__negdi2', 'SECT', '__text', True, 0), ('.umul', 'UNDF', None, True, 0)]
        self.assertTrue(all(G.integrity(ob(T), s1, '__negdi2', False).values()))
        self.assertTrue(G.exact_shape(ob(T), s1, '__negdi2', 40))
        self.assertFalse(G.exact_shape(ob(('__TEXT', '__text', 44)), s1, '__negdi2', 40))                       # size differs
        self.assertFalse(G.integrity(ob(T, ('__DATA', '__data', 4)), s1, '__negdi2', False)['sections_ok'])      # other section
        self.assertFalse(G.integrity(ob(T, C), s1, '__negdi2', False)['sections_ok'])                           # __const not allowed
        self.assertFalse(G.integrity(ob(C, T), s1, '__negdi2', True)['sections_ok'])                            # __text not first
        self.assertFalse(G.integrity(ob(T), s1 + [('__negdi2', 'SECT', '__text', True, 8)], '__negdi2', False)['name_once'])
        self.assertFalse(G.integrity(ob(T), [('__negdi2', 'SECT', '__text', False, 0)], '__negdi2', False)['name_once'])
        self.assertFalse(G.integrity(dict(ob(T), filetype=2), s1, '__negdi2', False)['mh_object'])
        s2 = [('__udivdi3', 'SECT', '__text', True, 0), ('___clz_tab', 'SECT', '__const', False, 0)]
        self.assertTrue(all(G.integrity(ob(('__TEXT', '__text', 44), C), s2, '__udivdi3', True).values()))
        self.assertTrue(G.exact_shape(ob(('__TEXT', '__text', 44), C), s2, '__udivdi3', 44))
        loc = s2 + [('___udivmoddi4', 'SECT', '__text', False, 44)]                                             # a local copy kept: valid, not exact
        self.assertTrue(all(G.integrity(ob(('__TEXT', '__text', 900), C), loc, '__udivdi3', True).values()))
        self.assertFalse(G.exact_shape(ob(('__TEXT', '__text', 900), C), loc, '__udivdi3', 44))
        self.assertFalse(G.exact_shape(ob(('__TEXT', '__text', 44), ('__TEXT', '__const', 255)), s2, '__udivdi3', 44))

    def test_judge(self):
        gate = dict(mh_object=True, sections_ok=True, name_once=True)
        f = [dict(section='__TEXT,__text', range=[0, 40], image_range=[0x100, 0x128], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)]
        l1 = dict(verdict='OBJECT_MATCH', reasons=[])
        pin = {'__TEXT,__text': 0x100}
        args = dict(run_ok=True, global_ok=True, compiled=True, gate=gate, shape=True, placements=pin, pin=pin, functions=f, l1=l1, addr=0x100, size=40, const_ok=True)
        self.assertEqual(G.judge(**args), dict(status='supported', supported=True))
        tab = dict(section='__TEXT,__const', range=[0, 256], image_range=[0, 256], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)
        self.assertTrue(G.judge(**dict(args, functions=f + [tab]))['supported'])                               # the table entry is filtered out
        for k, v in (('shape', False), ('placements', {'__TEXT,__text': 0x104}), ('const_ok', False), ('l1', dict(verdict='NOT_MATCH', reasons=['x'])),
                     ('functions', [dict(f[0], verdict='DIFF', bytes=1)]), ('functions', [dict(f[0], refs_unverified=1)]), ('functions', f + f)):
            self.assertEqual(G.judge(**dict(args, **{k: v}))['status'], 'not supported', k)
        self.assertEqual(G.judge(**dict(args, run_ok=False))['status'], 'invalid')
        self.assertEqual(G.judge(**dict(args, global_ok=False))['status'], 'invalid')
        self.assertEqual(G.judge(**dict(args, gate=dict(gate, sections_ok=False)))['status'], 'invalid')
        self.assertEqual(G.judge(**dict(args, compiled=False))['status'], 'compile failed')

    def test_sources(self):
        os.chdir(ROOT)
        rows = G.stage_sources()
        self.assertEqual(len(rows), 6 + 3 + 2 + 6)
        self.assertEqual(len({r[0] for r in rows}), len(rows))

    def test_original(self):
        os.chdir(ROOT)
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(G.original_ok(O))
        a = [u[2] for u in G.UNITS]
        self.assertEqual(a, sorted(a))
        self.assertEqual([a[i] + G.UNITS[i][3] for i in range(13)], a[1:])                                     # contiguous
        self.assertEqual(a[-1] + G.UNITS[-1][3] - a[0], 2936)


if __name__ == '__main__':
    unittest.main(verbosity=2)
