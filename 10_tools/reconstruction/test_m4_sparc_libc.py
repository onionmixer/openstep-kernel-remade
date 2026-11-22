#!/usr/bin/env python3
"""test_m4_sparc_libc.py -- plan 932: synthetic tests of m4_sparc_libc.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_libc as L

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
X86 = ('RUN /bin/cc -arch i386 -static -fwritable-strings -traditional-cpp -nostdinc -Isrc/nextdev/ansi -g -O4 -fno-omit-frame-pointer '
       '-funroll-all-loops -c src/src/machdep/i386/libc/index.c -o stage/L2_019__index.o')


def gate_obj(sections, filetype=1):
    return dict(filetype=filetype, sections=[dict(segname=a, sectname=b, size=c) for a, b, c in sections])


class Tst(unittest.TestCase):
    def test_line(self):
        k = L.sparc_libc_line(X86, 'k', 'P932k__L2_019__index.o')
        x = L.sparc_libc_line(X86, 'x', 'P932x__L2_019__index.o')
        self.assertEqual(k, X86.replace('-arch i386', '-arch sparc').replace('-g -O4 -fno-omit-frame-pointer -funroll-all-loops', '-g -O2 -fno-omit-frame-pointer')
                         .replace('stage/L2_019__index.o', 'stage/P932k__L2_019__index.o'))
        self.assertEqual(x, X86.replace('-arch i386', '-arch sparc').replace('stage/L2_019__index.o', 'stage/P932x__L2_019__index.o'))
        m = X86.replace(' -funroll-all-loops', '')                                           # the memchr group
        self.assertIn(' -g -O4 -fno-omit-frame-pointer -c ', L.sparc_libc_line(m, 'x', 'o.o'))
        self.assertIn(' -g -O2 -fno-omit-frame-pointer -c ', L.sparc_libc_line(m, 'k', 'o.o'))
        for bad in (X86.replace('-arch i386', '-arch m68k'), X86.replace('-O4', '-O3'), X86.replace(' -g ', ' -g -g '), X86.replace(' -c ', ' -c x -c ')):
            with self.assertRaises(AssertionError):
                L.sparc_libc_line(bad, 'k', 'o.o')
        with self.assertRaises(AssertionError):
            L.sparc_libc_line(X86, 'q', 'o.o')

    def test_commands(self):
        os.chdir(ROOT)
        for vid in L.IDS:
            runs, exps = L.commands(vid)
            self.assertEqual((len(runs), len(exps)), (12, 6))
            self.assertTrue(all(' -M ' in runs[i] for i in range(0, 12, 2)) and all(' -c ' in runs[i] for i in range(1, 12, 2)))
            self.assertEqual([e.split()[1] for e in exps], ['P932%s__%s__%s.o' % (vid, u[1], u[0]) for u in L.UNITS])
            self.assertTrue(all(r.split()[3] == 'sparc' for r in runs))
        rk, _ = L.commands('k')
        self.assertTrue(all(' -g -O2 -fno-omit-frame-pointer -c ' in r for r in rk[1::2]))
        rx, _ = L.commands('x')
        self.assertEqual(sum(' -funroll-all-loops ' in r for r in rx[1::2]), 5)               # memchr without

    def test_collect(self):
        ok = 'COLLECT FAILED\n   command 09 exit 1\n   EXPECT P932k__L2_008__memchr.o missing, empty or not Mach-O\n'
        f = {9: 'P932k__L2_008__memchr.o'}
        self.assertTrue(L.collect_ok(ok, f))
        self.assertFalse(L.collect_ok(ok, {}))                                                 # a failure when none expected
        self.assertTrue(L.collect_ok('published x (19 files)\n', {}))
        self.assertFalse(L.collect_ok(ok, {9: 'P932k__L2_016__strncat.o'}))                   # another EXPECT
        self.assertFalse(L.collect_ok(ok.replace('command 09', 'command 08'), {8: 'P932k__L2_008__memchr.o'}))   # a -M command
        self.assertFalse(L.collect_ok(ok + '   stage file set != manifest\n', f))              # another failure line
        two = ok + '   command 01 exit 1\n   EXPECT P932k__L2_019__index.o missing, empty or not Mach-O\n'
        self.assertTrue(L.collect_ok(two, {9: 'P932k__L2_008__memchr.o', 1: 'P932k__L2_019__index.o'}))   # mixed success: two compiles fail
        self.assertFalse(L.collect_ok(two, f))

    def test_gates(self):
        good = gate_obj([('__TEXT', '__text', 48)])
        S = [('_index', 'SECT', '__text', True, 0)]
        g = L.gates(good, S, '_index', 48)
        self.assertEqual(g, dict(mh_object=True, sections_ok=True, size_only=False, symbols_ok=True))
        self.assertTrue(L.gates(gate_obj([('__TEXT', '__text', 52)]), S, '_index', 48)['size_only'])
        self.assertFalse(L.gates(gate_obj([('__TEXT', '__text', 48), ('__TEXT', '__cstring', 0)]), S, '_index', 48)['sections_ok'])
        self.assertFalse(L.gates(gate_obj([('__TEXT', '__text', 48), ('__TEXT', '__cstring', 3)]), S, '_index', 48)['size_only'])
        self.assertFalse(L.gates(gate_obj([('__TEXT', '__text', 48)], filetype=2), S, '_index', 48)['mh_object'])
        for bad in (S + [('_x', 'SECT', '__text', False, 8)], S + [('_index', 'SECT', '__text', True, 0)], [('_index', 'SECT', '__text', True, 4)],
                    S + [('.udiv', 'UNDF', None, True, 0)], S + [('_a', 'ABS', None, True, 1)], [('_strchr', 'SECT', '__text', True, 0)]):
            self.assertFalse(L.gates(good, bad, '_index', 48)['symbols_ok'], bad)

    def test_judge(self):
        g = dict(mh_object=True, sections_ok=True, size_only=False, symbols_ok=True)
        f = [dict(range=[0, 48], image_range=[0xf0005248, 0xf0005278], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)]
        l1 = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = {'__TEXT,__text': hex(0xf0005248)}
        j = lambda **kw: L.judge(**dict(dict(run_ok=True, compiled=True, g=g, l1=l1, placements=pl, functions=f, addr=0xf0005248, size=48, global_ok=True), **kw))
        self.assertEqual(j()['status'], 'supported')
        self.assertEqual(j(run_ok=False)['status'], 'invalid')
        self.assertEqual(j(global_ok=False)['status'], 'invalid')
        self.assertEqual(j(compiled=False)['status'], 'compile failed')
        self.assertEqual(j(g=dict(g, symbols_ok=False))['status'], 'invalid')
        self.assertEqual(j(g=dict(g, sections_ok=False))['status'], 'invalid')
        self.assertEqual(j(g=dict(g, sections_ok=False, size_only=True))['status'], 'not supported')
        self.assertEqual(j(placements={'__TEXT,__text': hex(0xf00052fc)})['status'], 'not supported')          # _strchr has the same bytes
        self.assertEqual(j(l1=dict(verdict='NOT_MATCH', reasons=['x']))['status'], 'not supported')
        for k, v in (('range', [0, 44]), ('image_range', [0xf00052fc, 0xf000532c]), ('verdict', 'NOT_MATCH'), ('bytes', 4), ('refs_differ', 1), ('refs_unverified', 1)):
            self.assertEqual(j(functions=[dict(f[0], **{k: v})])['status'], 'not supported', k)
        self.assertEqual(j(functions=f + f)['status'], 'not supported')


if __name__ == '__main__':
    unittest.main(verbosity=2)
