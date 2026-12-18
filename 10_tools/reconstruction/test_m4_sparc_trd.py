#!/usr/bin/env python3
"""test_m4_sparc_trd.py -- plan 1012: tests of m4_sparc_trd.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_trd as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DFL = ['-dr', '-dj', '-ds', '-dL', '-dt', '-df', '-dc', '-dS', '-dl', '-dg', '-dR', '-dJ', '-dd']


def base_text():
    os.chdir(ROOT)
    return open(X.P05_SRC, encoding='latin1', newline='').read()


def edit(text, old, new, count=1):
    assert text.count(old) == count, (old, text.count(old))
    return text.replace(old, new)


FIX_HEAD = 'int\nfix_addr(rp)\n'
SIM_HEAD = 'int\nsimulate_unimp(rp)\n'
FIX_LINE = '\t\taddr = ((int)(inst << 19) >> 19) + rs1val;\n'
SIM_LINE = '\t\trs2 = (int)(inst << 19) >> 19;\n'


class Tst(unittest.TestCase):
    def test_dflags(self):
        self.assertEqual(X.ckd().DFLAGS, DFL)
        self.assertEqual(X.ckd().PASSES, ['rtl', 'jump', 'cse', 'loop', 'cse2', 'flow', 'combine', 'sched', 'lreg', 'greg', 'sched2', 'jump2', 'dbr'])

    def test_dump_line(self):
        os.chdir(ROOT)
        comp = X.p05_compile_line()
        w = comp.split()
        self.assertEqual(len(w), 41)
        got = X.dump_line(comp, 'd01', X.REL, DFL).split()
        want = ['RUNIN', 'stage/d01']
        for i, x in enumerate(w[1:], 1):
            if w[i - 1] in ('-imacros', '-c'):
                x = '@R/' + x
            elif w[i - 1] == '-o':
                x = '@R/stage/d01/trap.o'
            elif x.startswith('-Isrc/'):
                x = '-I@R/src/' + x[len('-Isrc/'):]
            if x == '-g':
                want += DFL
            want.append(x)
        self.assertEqual(got, want)
        self.assertIn('@R/src/src/machdep/sparc/trap.c', got)
        v = X.dump_line(comp, 'v01', X.VREL('v01'), DFL).split()
        self.assertEqual(v[v.index('-c') + 1], '@R/src/src/m4probe1012/v01/trap.c')
        self.assertEqual(v[v.index('-o') + 1], '@R/stage/v01/trap.o')
        for bad in (comp.replace(' -g ', ' -dr -g '), comp.replace(X.P05_OUT, 'stage/x.o'), comp.replace(' -Isrc/nextdev ', ' ')):
            with self.assertRaises(AssertionError):
                X.dump_line(bad, 'd01', X.REL, DFL)
        with self.assertRaises(AssertionError):
            X.dump_line(comp, 'd01', 'src/../x.c', DFL)

    def test_cmdfile_parses(self):
        os.chdir(ROOT)
        text = '# t\n' + X.dump_line(X.p05_compile_line(), 'd01', X.REL, DFL) + '\nEXPECT d01/trap.o\n'
        runs, exps = X.check_parse(text)[:2]
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0][:3], ['RUNIN', 'stage/d01', '/bin/cc'])
        self.assertEqual(exps, ['d01/trap.o'])
        self.assertFalse(os.path.exists('scratch/p1012/_parse_check.cmd'))

    def test_spans(self):
        S = X.spans(base_text().split('\n'))
        self.assertEqual(S, {'simulate_unimp': (1285, 1368), 'fix_addr': (1375, 1412)})   # p05 lines 1286-1369 and 1376-1413, 0-based

    def test_variant_rules(self):
        b = base_text()
        mk = lambda v: X.MARK(v) + '\n'
        self.assertEqual(X.variant_info(b, b, 'v01')[0], False)                                       # unchanged
        self.assertFalse(X.variant_ok(b, edit(b, FIX_HEAD, mk('v01') + FIX_HEAD), 'v01'))           # marker only
        f1 = edit(edit(b, FIX_LINE, '\t\taddr = rs1val + ((int)(inst << 19) >> 19);\n'), FIX_HEAD, mk('v01') + FIX_HEAD)
        self.assertEqual(X.variant_info(f1, f1, 'v01')[0], False)
        self.assertEqual(X.variant_info(b, f1, 'v01'), (True, ['fix_addr'], 3))
        self.assertFalse(X.variant_ok(b, f1, 'v02'))                                                  # wrong marker name
        bad = edit(edit(b, FIX_LINE, '\t\taddr = rs1val + ((int)(inst << 19) >> 19);\n'), SIM_HEAD, mk('v01') + SIM_HEAD)
        self.assertFalse(X.variant_ok(b, bad, 'v01'))                                                 # marker before an unchanged function
        both = edit(edit(edit(b, FIX_LINE, '\t\taddr = rs1val + ((int)(inst << 19) >> 19);\n'), SIM_LINE, '\t\trs2 = ((int)inst << 19) >> 19;\n'),
                    SIM_HEAD, mk('v03') + SIM_HEAD)
        self.assertEqual(X.variant_info(b, both, 'v03'), (True, ['simulate_unimp', 'fix_addr'], 5))
        out = edit(f1, 'static int\tfa_getreg();\n', 'static int fa_getreg();\n')                     # the gap between the functions
        self.assertFalse(X.variant_ok(b, out, 'v01'))
        pre = edit(f1, '\treturn (1);\n}\n\n/*\n * Simulate', '\treturn (1);\n}\n/*\n * Simulate')     # before the functions
        self.assertFalse(X.variant_ok(b, pre, 'v01'))
        two = edit(f1, FIX_LINE.replace('addr = ((int)(inst << 19) >> 19) + rs1val', 'addr = rs1val + ((int)(inst << 19) >> 19)'),
                   '/* plan 1012 v09 */\n' + FIX_LINE.replace('addr = ((int)(inst << 19) >> 19) + rs1val', 'addr = rs1val + ((int)(inst << 19) >> 19)'))
        self.assertFalse(X.variant_ok(b, two, 'v01'))                                                 # a second marker
        big = edit(f1, '\treturn (addr);\n}\n', '\t;\n' * 6 + '\treturn (addr);\n}\n')
        self.assertEqual(X.variant_info(b, big, 'v01'), (True, ['fix_addr'], 9))                      # 2 + 6 + 1 = 9 lines: allowed
        big2 = edit(f1, '\treturn (addr);\n}\n', '\t;\n' * 10 + '\treturn (addr);\n}\n')
        self.assertEqual(X.variant_info(b, big2, 'v01')[0], False)                                    # 13 > 12
        self.assertEqual(X.variant_info(b, big, 'v01', limit=12), X.variant_info(b, big, 'v01'))

    def test_variant_limit_exact(self):
        b = base_text()
        f = edit(edit(b, FIX_LINE, '\t\taddr = rs1val + ((int)(inst << 19) >> 19);\n'), FIX_HEAD, X.MARK('v01') + '\n' + FIX_HEAD)
        g9 = edit(f, '\treturn (addr);\n}\n', '\t;\n' * 9 + '\treturn (addr);\n}\n')                 # 2 + 9 + 1 = 12
        g10 = edit(f, '\treturn (addr);\n}\n', '\t;\n' * 10 + '\treturn (addr);\n}\n')               # 13
        self.assertEqual(X.variant_info(b, g9, 'v01'), (True, ['fix_addr'], 12))
        self.assertEqual(X.variant_info(b, g10, 'v01'), (False, ['fix_addr'], 13))

    def test_func_dump(self):
        t = '\n'.join([';; Function a', '', 'Register 66 used 2 times across 3 insns.', '(insn 1 0 2 (set (reg 8) (const_int 0)) -1 (nil)', '    (nil))', '',
                       ';; Reorg pass #1:', ';; Reorg function #0', ';; 3 insns needing delay slots', '',
                       ';; Function fix_addr', '', ';; Register 74 in 8.', ';; 3 regs to allocate: 68 72 69', ';; 68 conflicts: 68 69 72 0 8',
                       '68 in 24  69 in 25  ', ';; launching 12 before 13 with no stalls at T-1',
                       '(insn 5 4 6 (set (reg:SI 9 %o1)', '        (ashift:SI (reg:SI 16 %l0) (const_int 19))) -1 (nil)', '    (expr_list:REG_DEAD (reg:SI 16 %l0)',
                       '        (nil)))', '',
                       '(insn 7 5 8 (sequence[ ', '            (jump_insn 6 5 7 (set (pc) (label_ref 9)) -1 (nil)', '                (nil))',
                       '            (insn/s 3 6 7 (set (reg 8) (const_int 2)) -1 (nil)', '                (nil))', '        ] ) -1 (nil)', '    (nil))', '',
                       ';; Reorg pass #1:', ';; Reorg function #1', '',
                       ';; Function b', '', '(insn 9 8 10 (set (reg 8) (const_int 3)) -1 (nil)', '    (nil))', ''])
        out = X.func_dump(t, 'fix_addr')
        self.assertTrue(out[0].startswith('   records 2, insns 2, info lines 5; reorg stats: Reorg pass #1: | Reorg function #0 | 3 insns needing delay slots'))
        self.assertEqual(out[1:6], ['   ; ;; Register 74 in 8.', '   ; ;; 3 regs to allocate: 68 72 69', '   ; ;; 68 conflicts: 68 69 72 0 8',
                                    '   ; 68 in 24  69 in 25  ', '   ; ;; launching 12 before 13 with no stalls at T-1'])
        self.assertEqual(out[6], '      5 insn       (set (reg:SI 9 %o1) (ashift:SI (reg:SI 16 %l0) (const_int 19))) -1 (nil) (expr_list:REG_DEAD (reg:SI 16 %l0) (nil)))')
        self.assertEqual(out[7], '      7 SEQUENCE')
        self.assertTrue(out[8].startswith('           6 jump_insn  (set (pc) (label_ref 9))'))
        self.assertTrue(out[9].startswith('           3 insn/s     (set (reg 8) (const_int 2))'))
        self.assertEqual(len(out), 10)
        with self.assertRaises(AssertionError):
            X.func_dump(t, 'simulate_unimp')
        self.assertNotIn('Register 66 used 2 times across 3 insns.', ' '.join(out))       # function a's line stays out

    def test_ids_free_now(self):
        os.chdir(ROOT)
        self.assertTrue(X.ids_free('d01'))


if __name__ == '__main__':
    unittest.main()
