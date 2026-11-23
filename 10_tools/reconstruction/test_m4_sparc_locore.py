#!/usr/bin/env python3
"""test_m4_sparc_locore.py -- plan 942: tests of m4_sparc_locore.py (expectations from the SPARC encoding and the original, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_locore as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_decode(self):
        self.assertEqual(X.decode(0xd0800080, 0)[0], 'lda [%g0+%g0]4,%o0')         # op3 0x10, ASI 4
        self.assertEqual(X.decode(0xd0a00080, 0)[0], 'sta %o0,[%g0+%g0]4')         # op3 0x14
        with self.assertRaises(AssertionError):                                   # an ASI op with the i bit
            X.decode(0xd0802000, 0)
        self.assertEqual(X.decode(0x81c4e170, 0)[0], 'jmpl %l3+368,%g0')          # the plan 940 decoder underneath

    def test_uses(self):
        S = 0x273c000c                                   # sethi %hi(0xf0003000),%l3
        J = 0x81c4e170                                   # jmpl %l3+0x170,%g0
        O3 = 0xa614e170                                  # or %l3,0x170,%l3 (writes %l3)
        L1 = 0xd004e170                                  # ld [%l3+0x170],%o0
        BA = 0x10800002                                  # ba .+8
        self.assertEqual(X.uses_of([S, J], 0), [1])
        self.assertEqual(X.uses_of([S, O3, L1], 0), [1])                          # stops after the write of %l3
        self.assertEqual(X.uses_of([S, BA, L1, L1], 0), [2])                      # the delay slot counts, the one after it does not
        self.assertEqual(X.uses_of([S, 0x01000000, L1], 0), [2])

    def test_generate(self):
        os.chdir(ROOT)
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        w = X.original_words(O)
        self.assertEqual(len(w), 3218)
        t, undef, pairs = X.generated(O)
        L = t.split('\n')
        ins = [l for l in L if l.startswith('\t') and not l.startswith('\t.')]
        dat = [l for l in L if l.startswith('\t.long')]
        self.assertEqual((len(ins), len(dat), pairs), (3202, 16, 451))
        both = [l for l in L if l.startswith('\t.long') or (l.startswith('\t') and not l.startswith('\t.'))]
        self.assertEqual([int(l.split('!')[1].split()[0], 16) for l in both], list(range(X.A, X.B, 4)))           # every address once, in file order
        self.assertEqual([int(l.split('!')[1].split()[1], 16) for l in ins], [x for i, x in enumerate(w) if not (0xf0003000 <= X.A + 4 * i < 0xf0003040)])
        self.assertEqual([int(l.split()[1], 16) for l in dat], w[(0xf0003000 - X.A) // 4:(0xf0003040 - X.A) // 4])
        self.assertEqual(sum(1 for l in L if l.startswith('\t.globl')), 32)
        self.assertNotIn('.word', t)
        self.assertFalse([l for l in ins if l.split('\t')[1].split()[0] == 'sethi' and '%hi(' not in l])         # every sethi has its operands
        self.assertTrue(all(len(l.split('\t')[1].split()) >= 2 or l.split('\t')[1].split()[0] in ('nop',) for l in ins))
        self.assertEqual(len(undef), 104)
        self.assertIn('_eintstack', undef)
        self.assertNotIn('_kernel_stack', undef)                                  # the first alias in symbol-table order
        self.assertEqual(sum(1 for l in ins if '%hi(0xf0000000)' in l), 2)
        for word in (0x81c4e171, 0x81c4e570):                                     # a misaligned in-range target; a low part over 0x3ff
            bad = list(w)
            bad[(0xf0002018 - X.A) // 4] = word
            with self.assertRaises(AssertionError):
                X.generate(bad, X.ext_symbols(O))

    def test_gates_judge(self):
        undef = {'_trap', '_printf'}
        syms = [(n, 'SECT', '__text', True, a - X.A) for n, a in X.SYMS] + [(u, 'UNDF', None, True, 0) for u in undef]
        ob = dict(filetype=1, cputype=14, endian='big', sections=[dict(segname='__TEXT', sectname='__text', size=12872, align=2)])
        self.assertTrue(all(X.gates(ob, syms, undef).values()))
        self.assertFalse(X.gates(ob, syms, undef | {'_x'})['symbols_ok'])
        self.assertFalse(X.gates(dict(ob, sections=ob['sections'] + [dict(segname='__DATA', sectname='__data', size=4, align=2)]), syms, undef)['sections_ok'])
        spans = sorted({a for n, a in X.SYMS})
        f = [dict(section='__TEXT,__text', image_range=[a, 0], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0) for a in spans]
        self.assertEqual(X.judge(True, 'ok', dict(a=True), dict(verdict='OBJECT_MATCH', reasons=[], functions=f))['status'], 'supported')
        self.assertEqual(X.judge(True, 'ok', dict(a=True), dict(verdict='OBJECT_MATCH', reasons=[], functions=f[1:]))['status'], 'not supported')


if __name__ == '__main__':
    unittest.main(verbosity=2)
