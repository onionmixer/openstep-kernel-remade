#!/usr/bin/env python3
"""synthetic tests of the pure parts of m3_sparc_machdep.py (plan 810)."""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_sparc_machdep as M

DISP = ('#ifndef _X_\n#define _X_\n\n#if defined (__ppc__)\n#include "machdep/ppc/pmap.h"\n'
        '#elif defined (__i386__)\n#include "machdep/i386/pmap.h"\n#else\n#error architecture not supported\n#endif\n')


def ld(rs1, off, rd):
    return (3 << 30) | (rd << 25) | (0 << 19) | (rs1 << 14) | (1 << 13) | (off & 0x1fff)


def alu(op3, rs1, imm, rd):
    return (2 << 30) | (rd << 25) | (op3 << 19) | (rs1 << 14) | (1 << 13) | (imm & 0x1fff)


class T(unittest.TestCase):
    def test_add_branch(self):
        t = M.add_branch(DISP, 'pmap')
        self.assertEqual(t.split('\n')[:7], DISP.split('\n')[:7])
        self.assertIn('#include "machdep/i386/pmap.h"\n#elif defined (__sparc__)\t/* plan 810 test stage */\n'
                      '#include "machdep/sparc/pmap.h"\n#else\n', t)
        with self.assertRaises(AssertionError):
            M.add_branch(DISP, 'ast')

    def test_decode(self):
        self.assertTrue(M.is_ld_imm(ld(8, 0x24, 9), 0x24))
        self.assertFalse(M.is_ld_imm(ld(8, 0x24, 9), 0x20))
        self.assertTrue(M.is_alu_imm(alu(1, 8, -4, 8), 1, -4))     # and %o0,-4,%o0
        self.assertEqual(alu(1, 8, -4, 8), 0x900a3ffc)               # the original word at 0xf00669e0
        self.assertTrue(M.is_alu_imm(alu(0, 8, 0x234, 8), 0, 0x234))

    def test_chain(self):
        w = [ld(8, 0x24, 9), 0, ld(9, 0x20, 10)]
        self.assertEqual(M.site_values(w, [])['map_pmap_resident'], 1)
        w = [ld(8, 0x24, 9), ld(11, 0x20, 10)]                       # other base register
        self.assertEqual(M.site_values(w, [])['map_pmap_resident'], 0)
        w = [ld(8, 0x28, 8), 0, alu(0, 8, 0x234, 8)]
        self.assertEqual(M.site_values(w, [])['pcb_user_regs'], 1)

    def test_calls(self):
        calls = [(0, ['_splvm']), (5, ['_pmap_activate']), (7, ['_splx', '_spln'])]
        w = [0] * 9
        w[6] = 0x94102000
        v = M.site_values(w, calls)
        self.assertEqual(v['splvm_pmap_activate_splx'], ['94102000'])
        self.assertEqual(v['pcb_common_calls'], 0)
        self.assertEqual(M.site_values(w, [(0, ['_pcb_common_init'])])['pcb_common_calls'], 1)
        self.assertTrue(M.same_calls([['_splx']], [['_spln', '_splx']]))
        self.assertFalse(M.same_calls([['_splx']], [['_splx'], ['_a']]))
        self.assertFalse(M.same_calls([['_a']], [['_b']]))

    def test_headers(self):
        H = M.HEADERS[1]
        self.assertEqual(len(H), 8)                                  # xpr.h is copied, not authored
        self.assertNotIn('src/machdep/sparc/xpr.h', H)
        for k, v in H.items():
            self.assertIn('plan 810 test header', v, k)
            self.assertNotIn('Apple', v, k)
        self.assertIn('typedef int\tspl_t;', H['src/machdep/sparc/machspl.h'])
        self.assertNotIn('pcb_synch', H['src/machdep/sparc/thread.h'].split('*/', 1)[1])
        self.assertNotIn('MACHINE_AST', H['src/machdep/sparc/ast.h'].split('*/', 1)[1])


if __name__ == '__main__':
    unittest.main()
