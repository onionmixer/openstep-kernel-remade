#!/usr/bin/env python3
"""Synthetic tests of rule C (plan 807.2 step 6)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_functions as F4
import m2_sparc_functions_o7 as M
import test_m2_sparc_functions as T4

NOP, SAVE, RET, RESTORE, RETL = T4.NOP, T4.SAVE, T4.RET, T4.RESTORE, T4.RETL


def add_o7(k):
    return (2 << 30) | (15 << 25) | (15 << 14) | (1 << 13) | (k & 0x1fff)


def jmpl(rd, rs1):
    return (2 << 30) | (rd << 25) | (0x38 << 19) | (rs1 << 14)


def run(ws, unimp=(), rule_c=True, end=None):
    c = T4.code(ws, unimp=unimp)
    r = M.analyze_c(c, 0, len(ws) if end is None else end, {0}, rule_c=rule_c)
    return r, F4.verdict(r, 0, len(ws) if end is None else end, 0, 0, 0)


class RuleC(unittest.TestCase):
    # 0 save, 1 call, 2 add k,%o7,%o7, 3 nop, 4 ba 6, 5 nop, 6 ret, 7 restore
    BODY = [SAVE, T4.call(20), None, NOP, T4.br(T4.BA, 2), NOP, RET, RESTORE]

    def body(self, k):
        ws = list(self.BODY)
        ws[2] = add_o7(k)
        return ws

    def test_shift_to_epilogue(self):
        r, v = run(self.body(12))                 # continuation 1 + 2 + 3 = row 6 (ret)
        self.assertIn((1, 6, 'return'), r['edges'])
        self.assertNotIn((1, 3, 'return'), r['edges'])
        self.assertIn('unreached rows', v[1])     # rows 3-5 are reached by no other path here

    def test_shift_off(self):
        self.assertIn('call return unresolved', run(self.body(12), rule_c=False)[1][1])

    def test_negative_retry(self):
        ws = [SAVE, T4.call(20), add_o7(-8), RET, RESTORE]
        r, v = run(ws)
        self.assertIn((1, 1, 'return'), r['edges'])           # back to the call itself
        self.assertIn('unreached rows', v[1])                 # the epilogue is not invented

    def test_outside_and_alignment(self):
        self.assertIn('outside', run(self.body(400))[1][1])
        self.assertIn('call return unresolved', run(self.body(6))[1][1])

    def test_unimp_original_or_shifted(self):
        self.assertIn('call return unresolved', run(self.body(12), unimp=(3,))[1][1])
        self.assertIn('call return unresolved', run(self.body(12), unimp=(6,))[1][1])

    def test_register_call_rd(self):
        ws = self.body(12)
        ws[1] = jmpl(15, 8)                       # call %o0: links %o7
        self.assertIn((1, 6, 'return'), run(ws)[0]['edges'])
        ws[1] = jmpl(1, 8)                        # jmpl %o0,%g1: does not link %o7
        self.assertIn('call return unresolved', run(ws)[1][1])

    def test_other_o7_write(self):
        ws = self.body(12)
        ws[2] = (2 << 30) | (15 << 25) | (0x02 << 19) | (1 << 13) | 4      # or %g0,4,%o7
        self.assertIn('call return unresolved', run(ws)[1][1])


class Equivalence(unittest.TestCase):
    def test_flag_off_equals_plan_804(self):
        cases = [[SAVE, NOP, RET, RESTORE], [T4.br(T4.BNE_A, 4), NOP, RETL, NOP, RETL, NOP], [T4.br(T4.BA_A, 2), 0, RETL, NOP],
                 [SAVE, T4.call(10), T4.ADD_O7, RET, RESTORE], [SAVE, T4.call(10), NOP, 8, RET, RESTORE], [T4.JMP_G1, T4.RETT],
                 [T4.br(T4.BN, 9), NOP, RETL, NOP], [T4.TA, RETL, NOP]]
        for ws in cases:
            for unimp in ((), (3,)):
                c = T4.code(ws, unimp=unimp)
                a = F4.analyze(c, 0, len(ws), {0})
                b = M.analyze_c(c, 0, len(ws), {0}, rule_c=False)
                self.assertTrue(M.same(a, b), ws)


if __name__ == '__main__':
    unittest.main()
