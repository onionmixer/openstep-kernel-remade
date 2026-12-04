#!/usr/bin/env python3
"""test_m4_sparc_c3.py -- plan 960: tests of m4_sparc_c3.py (expectations rebuilt here from the plan 960 facts, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_c3 as X
import m5_sparc_probe as P

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
U = {u['unit']: u for u in X.UNITS}


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)
        cls.O = P.OrigImg('sparc')

    def test_original(self):
        for u in X.UNITS:
            self.assertTrue(X.original_ok(self.O, u), u['unit'])
        self.assertEqual([len(X.original_words(self.O, u)) for u in X.UNITS], [15, 40])
        bad = dict(U['zsasm'], hi=0xf00bb56c)                                     # one word short: the last extent and the next symbol differ
        self.assertFalse(X.original_ok(self.O, bad))

    def test_generate(self):
        t, undef, relocs, pairs = X.generated(self.O, U['EventShmemLock'])
        self.assertEqual((undef, relocs, pairs), (set(), {}, 0))
        for s in ('_ev_lock:', '_ev_unlock:', '_ev_try_lock:', 'ldstub [%o0+%g0],%o1', 'bne Lf00c2e30', 'bne Lf00c2e64', '\t.globl _ev_try_lock'):
            self.assertIn(s, t, s)
        t, undef, relocs, pairs = X.generated(self.O, U['zsasm'])
        self.assertEqual(undef, {'_zscurr', '_zsNcurr', '_set_intreg'})
        self.assertEqual(relocs, {0x04: 2, 0x08: 3, 0x2c: 2, 0x30: 3, 0x4c: 2, 0x50: 3, 0x74: 4, 0x80: 4})
        self.assertEqual(pairs, 3)
        for s in ('sethi %hi(_zscurr),%g1', 'or %g1,%lo(_zscurr),%g1', 'sethi %hi(_zsNcurr),%g1', 'or %g1,%lo(_zsNcurr),%g1', 'bne,a Lf00bb4fc',
                  'ba _set_intreg', 'sethi %hi(0x400000),%o0', 'jmpl %g1+%g0,%o7', 'save %sp,-96,%sp'):
            self.assertIn(s, t, s)
        self.assertNotIn('.word', t)
        self.assertNotIn('#import', t)

    def test_negative_words(self):
        u = U['zsasm']
        w = X.original_words(self.O, u)
        ext = X.ext_symbols(self.O, u)
        k = (0xf00bb4f4 - u['lo']) // 4                                           # bne,a
        w2 = list(w); w2[k] ^= 1 << 29                                            # annul bit cleared
        texts = X.plan_refs(w2, u['lo'], ext)[0]
        self.assertTrue(texts[k].startswith('bne ') and not texts[k].startswith('bne,a'), texts[k])
        k = (0xf00bb4d8 - u['lo']) // 4                                           # or %g1,496,%g1 -> register form
        w3 = list(w); w3[k] &= ~(1 << 13)
        texts, labels, undef, relocs, pairs = X.plan_refs(w3, u['lo'], ext)
        self.assertNotIn(0x08, relocs)
        self.assertEqual(texts[k - 1], 'sethi %hi(0xf013f400),%g1')               # the sethi without a use is a constant
        self.assertEqual(pairs, 2)

    def test_unit_states(self):
        ok4 = [['00', '0'], ['01', '0'], ['02', '0'], ['03', '0']]
        self.assertEqual(X.unit_states(True, ok4, 2, [True, True]), ['ok', 'ok'])
        second = [['00', '0'], ['01', '0'], ['02', '0'], ['03', '1']]
        self.assertEqual(X.unit_states(True, second, 2, [True, False]), ['ok', 'compile failed'])
        self.assertEqual(X.unit_states(True, second, 2, [True, True]), ['ok', 'bad'])        # an object despite a failed compile
        self.assertEqual(X.unit_states(True, ok4, 2, [True, False]), ['ok', 'bad'])         # no object despite success
        self.assertEqual(X.unit_states(False, ok4, 2, [True, True]), ['bad', 'bad'])
        self.assertEqual(X.unit_states(True, ok4[:3], 2, [True, True]), ['bad', 'bad'])
        dep = [['00', '0'], ['01', '0'], ['02', '1'], ['03', '1']]
        self.assertEqual(X.unit_states(True, dep, 2, [True, False]), ['ok', 'bad'])

    def test_compile_line(self):
        L = open(os.path.join(X.BASE_RUN, 'run.cmd')).read().split('\n')
        k = [l for l in L if l.startswith('RUN ') and l.endswith(' -o ' + X.KOUT)][0]
        c = X.compile_line(k, 'src/machdep/sparc/zsasm.s', 'P960p01__zsasm.o')
        a, b = k.split(), c.split()
        self.assertEqual([(i, b[i]) for i in range(len(a)) if a[i] != b[i]], [(37, 'src/src/machdep/sparc/zsasm.s'), (39, 'stage/P960p01__zsasm.o')])
        mid = [l for l in L if l.startswith('RUN ') and l.endswith(' -o stage/V959__S4_004__midasm.o')][0]
        self.assertEqual(X.compile_line(k, 'src/machdep/sparc/midasm.s', 'V959__S4_004__midasm.o'), mid)   # the adopted assembly line, rebuilt
        with self.assertRaises(AssertionError):
            X.compile_line(k.replace('strchr.c', 'strrchr.c'), 'src/machdep/sparc/zsasm.s', 'x.o')

    def test_gates_judge(self):
        u = U['zsasm']
        block = X.block_syms(self.O, u)
        undef = {'_zscurr', '_zsNcurr', '_set_intreg'}
        want = {0x04: 2, 0x08: 3, 0x2c: 2, 0x30: 3, 0x4c: 2, 0x50: 3, 0x74: 4, 0x80: 4}
        rel = [dict(address=k, type=v) for k, v in want.items()] + [dict(address=0x123, type=1)] * 6
        ob = dict(filetype=1, cputype=14, endian='big', sections=[dict(segname='__TEXT', sectname='__text', size=160, align=2, relocs=rel)])
        syms = [(n, 'SECT', '__text', True, a - u['lo']) for n, a in block] + [(x, 'UNDF', None, True, 0) for x in undef]
        self.assertTrue(all(X.gates(ob, syms, undef, want, block, u).values()))
        for bad in ([dict(address=k, type=v) for k, v in want.items() if k != 0x74], rel + [dict(address=0x10, type=2)],
                    [dict(address=k, type=(3 if k == 0x04 else v)) for k, v in want.items()], rel + [dict(address=0x04, type=2)]):
            ob2 = dict(ob, sections=[dict(ob['sections'][0], relocs=bad)])
            self.assertFalse(X.gates(ob2, syms, undef, want, block, u)['relocations_ok'])
        self.assertFalse(X.gates(ob, syms[1:], undef, want, block, u)['symbols_ok'])
        ob3 = dict(ob, sections=[dict(ob['sections'][0], size=164)])
        self.assertFalse(X.gates(ob3, syms, undef, want, block, u)['sections_ok'])
        starts = [a for n, a in block]
        fs = [dict(section='__TEXT,__text', image_range=[a, b], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)
              for a, b in zip(starts, starts[1:] + [u['hi']])]
        g = {'x': True}
        l1 = dict(verdict='OBJECT_MATCH', reasons=[], functions=fs)
        self.assertTrue(X.judge(True, 'ok', g, l1, block, u)['supported'])
        self.assertFalse(X.judge(True, 'ok', g, dict(l1, functions=fs[:4]), block, u)['supported'])
        self.assertFalse(X.judge(True, 'ok', g, dict(l1, functions=[dict(fs[0], verdict='DIFF')] + fs[1:]), block, u)['supported'])
        self.assertEqual(X.judge(True, 'compile failed', None, None, block, u)['status'], 'compile failed')
        self.assertEqual(X.judge(False, 'ok', g, l1, block, u)['status'], 'invalid')
        self.assertEqual(X.judge(True, 'ok', {'x': False}, l1, block, u)['status'], 'not supported (gate)')


if __name__ == '__main__':
    unittest.main(verbosity=2)
