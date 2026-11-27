#!/usr/bin/env python3
"""test_m4_sparc_midasm.py -- plan 945: tests of m4_sparc_midasm.py (expectations from the SPARC encoding and the original, negative cases)."""
import sys, os, unittest, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_midasm as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def enc3(op3, rd, rs1, i=0, low=0):
    return (3 << 30) | (rd << 25) | (op3 << 19) | (rs1 << 14) | (i << 13) | low


class Tst(unittest.TestCase):
    def test_decode_fp(self):
        self.assertEqual(X.decode(0xc1020000, 0)[0], 'ld [%o0+%g0],%f0')            # op3 0x20
        self.assertEqual(X.decode(0xc108e000, 0)[0], 'ld [%g3+0],%fsr')             # op3 0x21, i = 1
        self.assertEqual(X.decode(0xc11a2000, 0)[0], 'ldd [%o0+0],%f0')             # op3 0x23
        self.assertEqual(X.decode(0xc1220000, 0)[0], 'st %f0,[%o0+%g0]')            # op3 0x24
        self.assertEqual(X.decode(0xc12ca080, 0)[0], 'st %fsr,[%l2+128]')           # op3 0x25
        self.assertEqual(X.decode(0xc134c002, 0)[0], 'std %fq,[%l3+%g2]')           # op3 0x26
        self.assertEqual(X.decode(0xc13ca000, 0)[0], 'std %f0,[%l2+0]')             # op3 0x27
        self.assertEqual(X.decode(0xf0fe4400, 0)[0], 'swapa [%i1+%g0]32,%i0')      # op3 0x1f, ASI 0x20
        with self.assertRaises(AssertionError):                                   # swapa with the i bit
            X.decode(enc3(0x1f, 24, 25, 1), 0)
        with self.assertRaises(AssertionError):                                   # odd double FP register
            X.decode(enc3(0x23, 1, 8), 0)
        with self.assertRaises(AssertionError):                                   # %fsr with rd != 0
            X.decode(enc3(0x21, 2, 8), 0)
        with self.assertRaises(ValueError):                                       # FPop is outside the decoder
            X.decode(0x81a00020, 0)
        self.assertEqual(X.decode(0xd0800080, 0)[0], 'lda [%g0+%g0]4,%o0')         # the plan 942 decoder underneath

    def test_writes_and_uses(self):
        self.assertEqual(X.writes(0xc1020000), set())                             # ld [..],%f0 writes no integer register
        self.assertEqual(X.writes(0xc1220000), set())                             # st %f0,[..]
        self.assertEqual(X.writes(0xf0fe4400), {24})                              # swapa writes %i0
        S = 0x1b3c0464                                   # sethi %hi(0xf0119000),%o5
        ST = 0xc0236300                                  # st %g0,[%o5+768]
        BNEA = 0x32800005                                # bne,a
        BA = 0x10800005                                  # ba
        CALL = 0x40000010
        NOP = 0x01000000
        self.assertEqual(X.uses_of([S, BNEA, NOP, ST], 0), [3])                   # the fall-through of a conditional branch is followed
        self.assertEqual(X.uses_of([S, BA, NOP, ST], 0), [])                      # not after ba
        self.assertEqual(X.uses_of([S, CALL, NOP, ST], 0), [])                    # not after call
        self.assertEqual(X.uses_of([S, BA, ST, ST], 0), [2])                      # the delay slot counts
        LDF5 = enc3(0x20, 13, 8)                         # ld [%o0+%g0],%f13 (rd field 13 = %o5's number)
        self.assertEqual(X.uses_of([S, LDF5, ST], 0), [2])                        # an FP load does not end the scan
        self.assertEqual(X.uses_of([S, NOP, ST], 0, data={1}), [])                # a data word ends it

    def test_strings(self):
        self.assertEqual(X.ascii_text(b'a\nb'), '"a\\nb"')
        self.assertEqual(X.ascii_text(b'q"\\'), '"q\\"\\\\"')
        with self.assertRaises(AssertionError):
            X.ascii_text(b'\x01')
        d = X.data_words()
        runs = {k: v for k, v in d.items() if v[0] == 'strings'}
        self.assertEqual(sorted(X.A + 4 * k for k in runs), [0xf0095004, 0xf00950cc, 0xf0095508])
        self.assertEqual(len(runs[(0xf0095508 - X.A) // 4][1]), 3)                # strings three to five are one run
        self.assertEqual(sum(1 for v in d.values() if v == ('zero',)), 4)
        self.assertEqual(sum(1 for v in d.values() if v[0] != 'zero'), (0xf0095038 - 0xf0095004 + 0xf0095100 - 0xf00950cc + 0xf0095580 - 0xf0095508) // 4)

    def test_generate(self):
        os.chdir(ROOT)
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        w = X.original_words(O)
        self.assertEqual(len(w), 2921)
        t, undef, relocs, pairs = X.generated(O)
        L = t.split('\n')
        self.assertEqual((len(undef), pairs), (87, 135))
        self.assertEqual(dict(collections.Counter(relocs.values())), {X.RT_WDISP30: 12, X.RT_WDISP22: 9, X.RT_HI22: 132, X.RT_LO10: 135})
        self.assertIn('\tst %g0,[%o5+%lo(_bcopy_res)]\t! f0094fe0 c0236300', L)
        self.assertIn('\tst %fsr,[%o4+%lo(_fpu_exists+4)]\t! f0095120 c12b20cc', L)
        self.assertIn('\tsethi %hi(0xf0000000),%g1\t! f0096894 033c0000', L)
        self.assertIn('\tba sys_rtt\t! f0095220 10bdb8a0', L)                       # an outside branch (WDISP22)
        self.assertIn('\tba,a st_chk_flt\t! f0095c68 30bdb5f3', L)
        self.assertEqual(sum(1 for l in L if l.startswith('\t.globl ')), 224)
        self.assertEqual(sum(1 for l in L if l.startswith('\t.ascii ')), 5)
        self.assertEqual(sum(1 for l in L if l.startswith('\t.long 0x0\t')), 4)
        self.assertEqual(sum(1 for l in L if l.startswith('\t.byte 0')), 5 + 7)
        self.assertFalse(any(l.startswith('\t.word') for l in L))
        ins = [l for l in L if l.startswith('\t') and not l.startswith('\t.')]
        self.assertEqual(len(ins), 2921 - 4 - (0xf0095038 - 0xf0095004 + 0xf0095100 - 0xf00950cc + 0xf0095580 - 0xf0095508) // 4)
        for l in ins:                                                             # every instruction line's comment word = the original
            pc, word = l.split('! ')[1].split()[:2]
            self.assertEqual(int(word, 16), w[(int(pc, 16) - X.A) // 4], l)

    def test_gates_judge(self):
        blk = [('_a', X.A), ('_b', X.A + 8)]
        ob = dict(filetype=1, cputype=14, endian='big', sections=[dict(segname='__TEXT', sectname='__text', size=X.TEXT_SIZE, align=2,
                                                                      relocs=[dict(address=0, type=2), dict(address=4, type=1), dict(address=8, type=3)])])
        syms = [('_a', 'SECT', '__text', True, 0), ('_b', 'SECT', '__text', True, 8), ('_u', 'UNDF', None, True, 0)]
        self.assertTrue(all(X.gates(ob, syms, {'_u'}, {0: 2, 8: 3}, blk).values()))
        self.assertFalse(X.gates(ob, syms, {'_u'}, {0: 2, 8: 3, 12: 3}, blk)['relocations_ok'])     # a pair left without relocation
        self.assertFalse(X.gates(ob, syms, {'_u'}, {0: 2, 8: 2}, blk)['relocations_ok'])            # wrong type
        self.assertFalse(X.gates(ob, syms, set(), {0: 2, 8: 3}, blk)['symbols_ok'])
        self.assertEqual(X.judge(False, 'ok', None, None, blk)['status'], 'invalid')
        self.assertEqual(X.judge(True, 'compile failed', None, None, blk)['status'], 'compile failed')


if __name__ == '__main__':
    unittest.main(verbosity=2)
