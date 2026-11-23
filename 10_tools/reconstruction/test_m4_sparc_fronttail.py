#!/usr/bin/env python3
"""test_m4_sparc_fronttail.py -- plan 940: tests of m4_sparc_fronttail.py (expectations written here from the SPARC v7 encoding, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_fronttail as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    def test_decode(self):
        D = lambda w, pc=0x1000: X.decode(w, pc)
        self.assertEqual(D(0x81c3e008)[0], 'jmpl %o7+8,%g0')                      # retl
        self.assertEqual(D(0x99230009)[0], 'mulscc %o4,%o1,%o4')                  # rs2 form
        self.assertEqual(D(0x99230000)[0], 'mulscc %o4,%g0,%o4')
        self.assertEqual(D(0x818c0000)[0], 'wr %l0,%g0,%psr')                     # op3 0x31 (plan 940.6, item 1)
        self.assertEqual(D(0x81820000)[0], 'wr %o0,%g0,%y')
        self.assertEqual(D(0xa7500000)[0], 'rd %wim,%l3')
        self.assertEqual(D(0x91400000)[0], 'rd %y,%o0')
        self.assertEqual(D(0xc41dc000)[0], 'ldd [%l7+%g0],%g2')                    # i = 0, rs2 %g0
        self.assertEqual(D(0xc43dc000)[0], 'std %g2,[%l7+%g0]')
        self.assertEqual(D(0x81cca004)[0], 'rett %l2+4')
        self.assertEqual(D(0x83d02002)[0], 'te %g0+2')
        self.assertEqual(D(0x01000000), ('nop', 'insn', None))
        self.assertEqual(D(0x2f3c0429), ('sethi', 'sethi', 0xf010a400))
        self.assertEqual(D(0x9de3bf98)[0], 'save %sp,-104,%sp')                    # negative simm13
        self.assertEqual(D(0xd007bff8)[0], 'ld [%fp-8],%o0')
        self.assertEqual(D(0x10bff021, 0xf00070ec), ('ba', 'branch', 0xf0003170))   # backward displacement
        self.assertEqual(D(0x32bff071, 0xf0006fac), ('bne,a', 'branch', 0xf0003170))  # annul bit
        self.assertEqual(D(0x40000010, 0x2000), ('call', 'call', 0x2040))
        for bad in (0x00000000 | (3 << 22), 0x81b00000, 0xc1000000 | (0x30 << 19)):   # unimp-like op2, op3 0x36 (FPop), memory op3 0x30
            with self.assertRaises(ValueError):
                D(bad)

    def test_generate(self):
        os.chdir(ROOT)
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        w = X.original_words(O)
        self.assertEqual(len(w), 2629)
        t = X.generate(w)
        L = t.split('\n')
        ins = [l for l in L if l.startswith('\t') and not l.startswith('\t.')]
        self.assertEqual(len(ins), 2629)
        self.assertEqual([int(l.split('!')[1].split()[1], 16) for l in ins], w)          # every original word, in order, named in its comment
        self.assertEqual(sum(1 for l in L if l.startswith('\t.globl')), 30)
        self.assertEqual(sum(1 for l in ins if '%hi(Ldata)' in l), 5)
        self.assertEqual(sum(1 for l in ins if '_sys_trap' in l), 3)
        self.assertNotIn('.word', t)
        self.assertEqual(L[-5:-1], ['\t.long 0'] * 4)
        with self.assertRaises(AssertionError):                                       # an outside branch that is not a known external
            X.generate(w, external={})
        bad = list(w)
        i = (0xf0006fb8 - X.A) // 4
        bad[i] = 0x8e15e3c0                                                            # the or after the sethi with another rd
        with self.assertRaises(AssertionError):
            X.generate(bad)

    def test_gates_judge(self):
        syms = [(n, 'SECT', '__text', True, a - X.A) for n, a in X.SYMS] + [('_sys_trap', 'UNDF', None, True, 0)]
        ob = dict(filetype=1, cputype=14, endian='big', sections=[dict(segname='__TEXT', sectname='__text', size=10516, align=2),
                                                                   dict(segname='__DATA', sectname='__data', size=16, align=3)])
        self.assertTrue(all(X.gates(ob, syms).values()))
        self.assertFalse(X.gates(ob, syms + [('Lf0005f48', 'SECT', '__text', False, 0)])['symbols_ok'])     # a surviving local label
        self.assertFalse(X.gates(dict(ob, sections=[ob['sections'][0], dict(ob['sections'][1], size=12)]), syms)['sections_ok'])
        spans = sorted({a for n, a in X.SYMS})
        f = [dict(section='__TEXT,__text', image_range=[a, 0], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0) for a in spans]
        l1 = dict(verdict='OBJECT_MATCH', reasons=[], functions=f)
        self.assertEqual(len(spans), 29)
        self.assertEqual(X.judge(True, 'ok', dict(a=True), l1, True)['status'], 'supported')
        self.assertEqual(X.judge(True, 'ok', dict(a=True), l1, False)['status'], 'not supported')
        self.assertEqual(X.judge(True, 'ok', dict(a=True), dict(l1, functions=f[:-1]), True)['status'], 'not supported')
        self.assertEqual(X.judge(True, 'ok', dict(a=False), l1, True)['status'], 'not supported (gate)')
        self.assertEqual(X.judge(True, 'compile failed', None, None, None)['status'], 'compile failed')


if __name__ == '__main__':
    unittest.main(verbosity=2)
