#!/usr/bin/env python3
"""synthetic-word tests of sparc_disasm.py (plan 819 gate c): aliases, hidden fields, sign boundaries, special
registers, ASI and the otool .long rules.  Expected texts follow rows of the original listing (addresses noted)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sparc_disasm as D

G0, G1, G2, G4, O0, O1, O2, O7, SP, L0, L2, L3, I0, I7 = 0, 1, 2, 4, 8, 9, 10, 15, 14, 16, 18, 19, 24, 31


def f3(op, rd, op3, rs1, i, x, asi=0):
    w = (op << 30) | (rd << 25) | (op3 << 19) | (rs1 << 14) | (i << 13)
    return w | (x & 0x1fff) if i else w | (asi << 5) | (x & 31)


def f2(a, cond, op2, disp):
    return (a << 29) | (cond << 25) | (op2 << 22) | (disp & 0x3fffff)


def T(w, a=0):
    return D.decode(w, a)['text']


class Aliases(unittest.TestCase):
    def test_two_mov_forms(self):                          # 0xb0100008 (713 rows) and 0xb0122000 (1 row)
        a, b = D.decode(0xb0100008), D.decode(0xb0122000)
        self.assertEqual(a['text'], 'mov\t%o0,%i0')
        self.assertEqual(b['text'], 'mov\t%o0,%i0')
        self.assertEqual((a['i'], a['rs1'], a['rs2']), (0, G0, O0))
        self.assertEqual((b['i'], b['rs1'], b['simm13']), (1, O0, 0))
        self.assertNotEqual(a['form'], b['form'])

    def test_or_forms(self):
        self.assertEqual(T(f3(2, O1, 2, G0, 1, 0)), 'clr\t%o1')
        self.assertEqual(T(0x8c100000), 'mov\t%g0,%g6')          # 0xf00031b8: or %g0,%g0 is not clr
        self.assertEqual(T(f3(2, L0, 2, G0, 1, 0x201)), 'mov\t0x201,%l0')
        self.assertEqual(T(f3(2, O1, 2, O1, 1, 0x10)), 'or\t0x10,%o1,%o1')   # 0xf00030c8

    def test_cmp_tst_btst(self):
        self.assertEqual(T(f3(2, G0, 0x14, O1, 1, 0)), 'cmp\t%o1,0x0')         # 0xf0009104
        self.assertEqual(T(f3(2, G0, 0x14, G1, 0, G0)), 'cmp\t%g1,%g0')
        self.assertEqual(T(0x80908000), 'tst\t%g2')                           # 0xf00033a8
        self.assertEqual(T(0x80924008), 'orcc\t%o1,%o0,%g0')                  # 0xf0006608
        self.assertEqual(T(0x808d4013), 'btst\t%l5,%l3')                      # 0xf0003190
        self.assertEqual(T(0x808a2001), 'btst\t0x1,%o0')                      # 0xf00099d4

    def test_inc_dec(self):
        self.assertEqual(T(f3(2, G1, 0, G1, 1, 1)), 'inc\t%g1')
        self.assertEqual(T(f3(2, G2, 0, G1, 1, 1)), 'add\t0x1,%g1,%g2')
        self.assertEqual(T(f3(2, G1, 0x14, G1, 1, 1)), 'deccc\t%g1')
        self.assertEqual(T(f3(2, G2, 4, G0, 1, 1)), 'sub\t%g0,0x1,%g2')       # imm second for sub

    def test_ret_jmp(self):
        self.assertEqual(T(0x81c7e008), 'ret\t')
        self.assertEqual(T(0x81c3e008), 'retl\t')
        self.assertEqual(T(f3(2, G0, 0x38, L3, 1, 0x170)), 'jmp\t%l3+0x170')
        self.assertEqual(T(f3(2, O7, 0x38, G1, 0, G0)), 'call\t%g1')
        self.assertEqual(T(f3(2, G0, 0x3c, G0, 0, G0)), 'save\t')
        self.assertEqual(T(f3(2, SP, 0x3c, SP, 1, -0x68)), 'save\t%sp,0xffffff98,%sp')


class Signs(unittest.TestCase):
    def test_simm13(self):
        lo, hi = D.decode(f3(2, G1, 0, G1, 1, -4096)), D.decode(f3(2, G1, 0, G1, 1, 4095))
        self.assertEqual((lo['simm13'], lo['text']), (-4096, 'add\t0xfffff000,%g1,%g1'))
        self.assertEqual((hi['simm13'], hi['text']), (4095, 'add\t0xfff,%g1,%g1'))

    def test_disp22(self):
        a = 0xf0400000
        d = D.decode(f2(0, 8, 2, -(1 << 21)), a)
        self.assertEqual((d['disp22'], d['target']), (-(1 << 21), a - (1 << 23)))
        d = D.decode(f2(1, 8, 2, (1 << 21) - 1), a)
        self.assertEqual(d['disp22'], (1 << 21) - 1)
        self.assertEqual(d['text'], 'b,a\t 0x%x' % (a + 4 * ((1 << 21) - 1)))
        self.assertEqual(T(f2(0, 1, 2, -1), 0x1000), 'be\t0xffc')

    def test_disp30(self):
        d = D.decode((1 << 30) | 0x3fffffff, 0xf0003000)
        self.assertEqual((d['disp30'], d['text']), (-1, 'call\t0xf0002ffc'))
        d = D.decode((1 << 30) | (1 << 29), 0)
        self.assertEqual(d['disp30'], -(1 << 29))
        self.assertEqual(d['target'], (-(1 << 31)) & 0xffffffff)


class Special(unittest.TestCase):
    def test_rd_wr(self):
        self.assertEqual(T(f3(2, G1, 0x28, G0, 0, 0)), 'rd\t%y,%g1')
        self.assertEqual(T(f3(2, L0, 0x29, G0, 0, 0)), 'mov\t%psr,%l0')
        self.assertEqual(T(0x81884000), 'mov\t%g1,%psr')                      # 0xf0003054
        self.assertEqual(T(0x81902002), 'mov\t%g0,0x2,%wim')                  # 0xf000304c
        self.assertEqual(T(0x81902000), 'mov\t%g0,%wim')                      # 0xf0003678
        self.assertEqual(T(0x818c2020), 'mov\t%l0,0x20,%psr')                 # 0xf0003338
        self.assertEqual(T(0x81988000), 'mov\t%g2,%tbr')                      # 0xf00030fc
        self.assertEqual(T(0x81804000), 'mov\t%g1,%y')                        # 0xf0003700

    def test_traps(self):
        self.assertEqual(T(0x91d02008), 'ta\t0x8')
        self.assertEqual(T(0x83d02002), 'te\t0x2')
        self.assertEqual(T(0x81cbc000), 'rett\t%o7')
        self.assertEqual(T(0x81cba004), 'rett\t%sp+0x4')

    def test_fp(self):
        self.assertEqual(T(0xc3020000), 'ld\t[%o0],%f1')
        self.assertEqual(T(0xc10d6080), 'ld\t[%l5+0x80],%fsr')
        self.assertEqual(T(0xc12ca080), 'st\t%fsr,[%l2+0x80]')
        self.assertEqual(T(0xc134c002), 'std\t%fq,[%l3+%g2]')
        self.assertEqual(T(0xc53ca008), 'std\t%f2,[%l2+0x8]')
        self.assertEqual(T(0xc51a2008), 'ldd\t[%o0+0x8],%f2')


class Asi(unittest.TestCase):
    def test_alternate(self):
        d = D.decode(f3(3, O0, 0x10, G0, 0, G0, asi=4))
        self.assertEqual((d['asi'], d['text']), (4, 'lda\t[%g0](4),%o0'))
        self.assertEqual(T(f3(3, O0, 0x14, O1, 0, G0, asi=4)), 'sta\t%o0,[%o1](4)')
        self.assertEqual(T(f3(3, O1, 0x19, O0, 0, G0, asi=47)), 'ldsba\t[%o0](47),%o1')
        self.assertEqual(T(f3(3, I0, 0x1f, 25, 0, G0, asi=32)), 'swapa\t[%i1](32),%i0')


class Long(unittest.TestCase):
    def test_ldub_rule(self):
        d = D.decode(0xf008120c)                                              # ldub, i=0, bits 12:5 = 0x90
        self.assertEqual((d['text'], d['otool_long']), ('.long 0xf008120c', 'ldub i=0 bits12:5 != 0'))
        self.assertEqual((d['op3'], d['i'], d['bits12_5']), (1, 0, 0x90))
        self.assertEqual(T(f3(3, G1, 1, O2, 0, G0)), 'ldub\t[%o2],%g1')              # bits 12:5 = 0 (485 rows)

    def test_ld_keeps_text(self):                                             # ld, i=0, bits 12:5 != 0 prints (354 rows)
        self.assertEqual(T(f3(3, I0, 0, G2, 0, G4, asi=1)), 'ld\t[%g2+%g4],%i0')

    def test_format2(self):
        self.assertTrue(T(f2(0, 0, 1, 5)).startswith('.long '))
        self.assertTrue(T(f2(0, 0, 5, 5)).startswith('.long '))
        self.assertEqual(T(29 << 25), '.long 0x3a000000')
        self.assertEqual(T(0), 'unimp\t0x0')
        self.assertEqual(T(0x01000000), 'nop\t')
        self.assertEqual(T(f2(0, 19, 4, 0xf0003000 >> 10)), 'sethi\t0xf0003000,%l3')

    def test_unknown_op3(self):
        d = D.decode(f3(2, G1, 0x09, G1, 0, G1))                              # op3 0x09 is not a V8 integer op
        self.assertTrue(d['text'].startswith('.long ') and d['otool_long'])


class Note(unittest.TestCase):
    def test_split_note(self):
        self.assertEqual(D.split_note('ld\t[%o1+0xc],%o0\t! 0x200080c'), ('ld\t[%o1+0xc],%o0', 0x200080c))
        self.assertEqual(D.split_note('nop\t'), ('nop\t', None))

    def test_field_line(self):
        self.assertEqual(D.field_line(0x10, 0x40000001), '00000010 40000001 call disp30=1 op=1')


if __name__ == '__main__':
    unittest.main()
