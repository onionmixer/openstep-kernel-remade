#!/usr/bin/env python3
"""test_m4_sparc_mdc.py -- plan 947: tests of m4_sparc_mdc.py (expectations built here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_mdc as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        runs, exps = X.commands()
        self.assertEqual((len(runs), len(exps)), (28, 14))
        X86 = X.x86_lines()
        for j, (unit, key, funcs) in enumerate(X.UNITS):
            a = X86[unit].split()
            xl, ml = runs[4 * j + 1].split(), runs[4 * j + 3].split()
            d = [i for i in range(len(a)) if a[i] != xl[i]]
            if unit == 'kern_machdep':
                self.assertEqual(d, [3, len(a) - 1])                                         # only -arch and the output
            else:
                self.assertEqual(len(d), 3)                                                   # -arch, -O3 -> -O2, the output
                self.assertEqual((a[d[1]], xl[d[1]]), ('-O3', '-O2'))
            self.assertEqual(xl[3], 'sparc')
            self.assertEqual([i for i in range(len(xl)) if xl[i] != ml[i]], [xl.index('-c') + 1, len(xl) - 1])
            self.assertEqual(ml[ml.index('-c') + 1], 'src/src/machdep/m68k/%s.c' % unit)
            self.assertTrue(runs[4 * j].endswith(' -M src/src/machdep/i386/%s.c' % unit) and ' -c ' not in runs[4 * j])
            self.assertEqual(exps[2 * j:2 * j + 2], ['EXPECT P947x__%s__%s.o' % (key, unit), 'EXPECT P947m__%s__%s.o' % (key, unit)])
        with self.assertRaises(AssertionError):                                              # a group that is neither the x86 kernel triple nor D183
            X.sparc_x_line(X86['kern_machdep'].replace(' -O2 ', ' -O1 '), 'x.o')

    def test_collect(self):
        out = {1: 'A.o', 3: 'B.o', 5: 'C.o'}
        self.assertTrue(X.collect_ok('published 5 files', {}, out))
        ok = 'COLLECT FAILED\ncommand 3 exit 1\nEXPECT B.o missing, empty or not Mach-O\n'
        self.assertTrue(X.collect_ok(ok, {3: 1}, out))
        both = 'COLLECT FAILED\ncommand 2 exit 1\ncommand 3 exit 1\nEXPECT B.o missing, empty or not Mach-O\n'
        self.assertTrue(X.collect_ok(both, {2: 1, 3: 1}, out))                                # -M and its compile
        self.assertFalse(X.collect_ok('COLLECT FAILED\ncommand 2 exit 1\n', {2: 1}, out))     # -M alone
        self.assertFalse(X.collect_ok(ok + 'other\n', {3: 1}, out))
        self.assertFalse(X.collect_ok(ok, {3: 2}, out))                                       # exit code differs
        self.assertFalse(X.collect_ok(ok.replace('B.o', 'C.o'), {3: 1}, out))
        self.assertFalse(X.collect_ok('published', {3: 1}, out))

    def test_gates_judge(self):
        f = [('_a', 0x1000, 8), ('_b', 0x1008, 12)]
        ob = dict(filetype=1, cputype=14, endian='big', sections=[dict(segname='__TEXT', sectname='__text', size=20)])
        syms = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 8), ('_u', 'UNDF', None, True, 0), ('_buf', 'COMMON', None, True, 4)]
        g = X.gates(ob, syms, f, {'_buf'})
        self.assertTrue(all(v for k, v in g.items() if k != 'commons'))
        self.assertEqual(g['commons'], ['_buf'])
        self.assertFalse(X.gates(ob, syms, f, set())['others_ok'])                            # a COMMON not in the original
        self.assertFalse(X.gates(ob, syms[:1] + syms[2:], f, {'_buf'})['definitions_ok'])
        self.assertFalse(X.gates(ob, [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 4)] + syms[2:], f, {'_buf'})['definitions_ok'])
        self.assertFalse(X.gates(ob, syms + [('_l', 'SECT', '__text', False, 4)], f, {'_buf'})['definitions_ok'])   # a local text symbol
        self.assertFalse(X.gates(ob, syms + [('_z', 'ABS', None, True, 1)], f, {'_buf'})['others_ok'])
        self.assertFalse(X.gates(ob, syms + [('_u', 'UNDF', None, True, 0)], f, {'_buf'})['unique_ok'])
        ob2 = dict(ob, sections=ob['sections'] + [dict(segname='__TEXT', sectname='__cstring', size=0)])
        self.assertFalse(X.gates(ob2, syms, f, {'_buf'})['sections_ok'])                     # an extra (even empty) section
        fn = [dict(names=['_a'], range=[0, 8], image_range=[0x1000, 0x1008], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0),
              dict(names=['_b'], range=[8, 20], image_range=[0x1008, 0x1014], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)]
        l1 = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = {'__TEXT,__text': hex(0x1000)}
        self.assertEqual(X.judge(True, True, True, g, l1, pl, fn, f, True)['status'], 'supported')
        self.assertEqual(X.judge(True, True, True, g, l1, pl, fn[::-1], f, True)['status'], 'not supported')
        self.assertEqual(X.judge(True, True, True, g, l1, pl, [dict(fn[0], bytes=1), fn[1]], f, True)['status'], 'not supported')
        self.assertEqual(X.judge(True, True, True, dict(g, sections_ok=False), l1, pl, fn, f, True)['status'], 'gate')
        self.assertEqual(X.judge(True, False, False, None, None, None, None, f, True)['status'], 'preprocess failed')
        self.assertEqual(X.judge(True, True, False, None, None, None, None, f, True)['status'], 'compile failed')
        self.assertEqual(X.judge(False, True, True, g, l1, pl, fn, f, True)['status'], 'invalid')
        self.assertTrue(X.contiguous(f) and not X.contiguous([f[0], ('_b', 0x100c, 4)]))


if __name__ == '__main__':
    unittest.main(verbosity=2)
