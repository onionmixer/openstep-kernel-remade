#!/usr/bin/env python3
"""test_m4_sparc_mdb.py -- plan 949: tests of m4_sparc_mdb.py (expectations built here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_mdb as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_lines(self):
        os.chdir(ROOT)
        runs, exps = X.commands('01')
        self.assertEqual((len(runs), len(exps)), (10, 5))
        self.assertEqual([u for u, k, f in X.UNITS], ['kern_machdep', 'vm_machdep', 'in_cksum', 'mem', 'cons'])
        for j, (u, k, f) in enumerate(X.UNITS):
            self.assertIn(' -c src/src/machdep/i386/%s.c ' % u, runs[2 * j + 1])
            self.assertTrue(runs[2 * j + 1].endswith(' -o stage/P949p01__%s__%s.o' % (k, u)))
            self.assertTrue(runs[2 * j].endswith(' -M src/src/machdep/i386/%s.c' % u))
            self.assertEqual(exps[j], 'EXPECT P949p01__%s__%s.o' % (k, u))
        with self.assertRaises(AssertionError):
            X.vid('09')

    def test_gates_judge(self):
        f = [('_a', 0x1000, 8)]
        data = (0x2000, (5, 8))
        ob = dict(filetype=1, cputype=14, endian='big', sections=[dict(segname='__TEXT', sectname='__text', size=8, flags=0x400),
                                                                  dict(segname='__DATA', sectname='__data', size=5, flags=0)])
        syms = [('_a', 'SECT', '__text', True, 0), ('_s', 'SECT', '__data', False, 0), ('_u', 'UNDF', None, True, 0)]
        local = [('_s', 'SECT', '__data', False, 0)]
        g = X.gates(ob, syms, f, data, local, set())
        self.assertTrue(X.gate_ok(g))
        self.assertFalse(X.gate_ok(X.gates(ob, syms, f, None, local, set())))                     # data not expected
        self.assertFalse(X.gate_ok(X.gates(ob, syms, f, (0x2000, (8,)), local, set())))            # size not allowed
        self.assertFalse(X.gate_ok(X.gates(ob, syms, f, data, [], set())))                         # local data symbol not allowed
        ob3 = dict(ob, sections=[ob['sections'][0], dict(ob['sections'][1], flags=2)])
        self.assertFalse(X.gate_ok(X.gates(ob3, syms, f, data, local, set())))                     # not an ordinary section
        ob1 = dict(ob, sections=[ob['sections'][0]])
        self.assertTrue(X.gate_ok(X.gates(ob1, [syms[0], syms[2]], f, None, None, set())))
        fn = [dict(names=['_a'], section='__TEXT,__text', range=[0, 8], image_range=[0x1000, 0x1008], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)]
        l1 = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = {'__TEXT,__text': hex(0x1000), '__DATA,__data': hex(0x2000)}
        self.assertEqual(X.judge(True, True, True, g, l1, pl, fn, f, data, True)['status'], 'supported')
        self.assertEqual(X.judge(True, True, True, g, l1, {'__TEXT,__text': hex(0x1000)}, fn, f, data, True)['status'], 'not supported')   # data not pinned
        self.assertEqual(X.judge(True, True, True, g, dict(l1, verdict='NOT_MATCH'), pl, fn, f, data, True)['status'], 'not supported')
        self.assertEqual(X.judge(True, False, False, None, None, None, None, f, data, True)['status'], 'preprocess failed')
        self.assertEqual(X.judge(True, True, False, None, None, None, None, f, data, True)['status'], 'compile failed')
        self.assertEqual(X.judge(False, True, True, g, l1, pl, fn, f, data, True)['status'], 'invalid')


if __name__ == '__main__':
    unittest.main(verbosity=2)
