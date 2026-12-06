#!/usr/bin/env python3
"""tests of the pure parts of m4_sparc_sccd.py (plan 978.5, D301)."""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import m4_sparc_sccd as D


class T(unittest.TestCase):
    def test_line(self):
        D.p03_check()
        comp = D.p03_compile_line()
        x = D.dump_line_s(comp, 'd01').split()
        w = comp.split()
        self.assertEqual(x[:2], ['RUNIN', 'stage/d01'])
        self.assertEqual(sum(1 for t in x if '@R' in t), 14)
        g = x.index('-g')
        self.assertEqual(x[g - len(D.DFLAGS):g], D.DFLAGS)
        self.assertEqual(x[x.index('-c') + 1], '@R/src/src/bsd/dev/sparc/scsi_config.c')
        self.assertEqual(x[-2:], ['-o', '@R/stage/d01/scsi_config.o'])
        self.assertEqual(len(x), len(w) + 1 + len(D.DFLAGS))
        # the other words unchanged
        y = [t for t in x[2:] if t not in D.DFLAGS]
        self.assertEqual(len(y), len(w) - 1)
        diff = [(a, b) for a, b in zip(w[1:], y) if a != b]
        self.assertEqual(len(diff), 14)
        self.assertTrue(all(b.replace('@R/', '', 1) == a or a == D.P03_OUT or a == 'src/' + D.REL for a, b in diff))

    def test_one_s1_line(self):
        L = [l for l in open(D.P03_CMD).read().split('\n') if l.startswith('RUN ')]
        self.assertEqual(len(L), 4)
        self.assertTrue(D.p03_compile_line().endswith(' -o stage/P978p03__S1__scsi_config.o'))
        with self.assertRaises(AssertionError):
            D.dump_line_s([l for l in L if l.endswith('scsi_config0.o')][0], 'd01')

    def test_function_text(self):
        t = ';; Function a\n(insn 1 0 2 (x))\n\n;; Function scsi_slave\n(insn 1 0 2 (y))\n\n;; Function b\n(insn 1 0 2 (z))\n'
        f = D.function_text(t, 'scsi_slave')
        self.assertIn('(y)', f)
        self.assertNotIn('(x)', f)
        self.assertNotIn('(z)', f)
        with self.assertRaises(AssertionError):
            D.function_text(t, 'nosuch')

    def test_site_shape(self):
        recs = [(1, 'insn', '(insn 1 0 2 (set (reg:SI 70) (const_int 3)) -1 (nil) (nil))'),
                (2, 'insn', '(insn 2 1 3 (set (reg:SI 71) (mem:QI (plus:SI (reg:SI 80) (const_int 41)))) -1 (nil) (nil))'),
                (3, 'jump_insn', '(jump_insn 3 2 4 (set (pc) (if_then_else (eq (cc0) (const_int 0)) (label_ref 9) (pc))) -1 (nil) (nil))'),
                (4, 'insn', '(insn 4 3 5 (set (reg:SI 72) (gtu:SI (cc0) (const_int 0))) -1 (nil) (nil))'),
                (5, 'insn', '(insn 5 4 0 (set (reg/i:SI 24 %i0) (reg:SI 70)) -1 (nil) (nil))')]
        w = D.site_s(recs)
        self.assertEqual([u for u, k, x in w], [1, 2, 3, 4, 5])
        self.assertEqual(D.shape(w), [(3, 'branch'), (4, 'value')])
        self.assertIsNone(D.site_s(recs[:1]))
        a = D.anchors(recs)
        self.assertEqual([u for u, k, x in a], [1, 5])
        long = (9, 'insn', '(insn 9 8 10 (set (reg:SI 70) (plus:SI (reg:SI 71) (const_int 41))) -1 ' + 'x' * 600 + ')')
        self.assertTrue(len(D.site_s([long])[0][2]) > 500)   # no truncation

    def test_stabs(self):
        here = D.ABS_PREFIX + 'm4p978-d01/src/' + D.REL
        sa = [(here, 100, 1, 0, 0), ('x:F1', 36, 1, 0, 8)]
        sb = [('src/' + D.REL, 100, 1, 0, 0), ('x:F1', 36, 1, 0, 8)]
        r = D.stabs_compare(sa, sb, 'm4p978-d01')
        self.assertTrue(r['equal_after_path'])
        self.assertEqual([t[0] for t in r['only_here']], [here])
        sb2 = [('src/' + D.REL, 100, 1, 0, 0), ('x:F1', 36, 1, 0, 12)]   # a value difference is caught
        self.assertFalse(D.stabs_compare(sa, sb2, 'm4p978-d01')['equal_after_path'])

    # ---- step 2 (plan 978.8) ----
    def test_line_default(self):
        comp = D.p03_compile_line()
        saved = [l for l in open('08_build/runs/tools/m4p978-d01.cmd').read().split('\n') if l.startswith('RUNIN ')]
        self.assertEqual(saved, [D.dump_line_s(comp, 'd01')])
        self.assertEqual(D.dump_line_s(comp, 'd01'), D.dump_line_s(comp, 'd01', D.REL))
        a = D.dump_line_s(comp, 'v03', D.VREL('v03')).split()
        b = D.dump_line_s(comp, 'v03').split()
        self.assertEqual([(x, y) for x, y in zip(a, b) if x != y], [('@R/src/src/m4probe978/v03/scsi_config.c', '@R/src/src/bsd/dev/sparc/scsi_config.c')])
        runs, exps = D.batch_lines(comp, 'v01')
        self.assertEqual(len(runs), 9)
        self.assertEqual(exps[3], 'EXPECT v03/scsi_config.o')

    def test_variants(self):
        base = open(D.P03_SRC).read()
        want = {'v01': 2, 'v02': 2, 'v03': 5, 'v04': 5, 'v05': 6, 'v06': 2, 'v07': 3, 'v08': 4}
        import difflib
        for v in D.BATCH['v01']:
            t = open(D.VSRC(v)).read()
            self.assertTrue(D.variant_ok_s(base, t, v), v)
            if v != 'v00':
                b1 = D.split_slave(base)[1].split('\n')
                t1 = [l for l in D.split_slave(t)[1].split('\n') if l != '\t/* plan 978 %s */' % v]
                n = len([l for l in difflib.unified_diff(b1, t1, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')])
                self.assertEqual(n, want[v], v)
        t1 = open(D.VSRC('v01')).read()
        self.assertFalse(D.variant_ok_s(base, t1, 'v02'))                                      # wrong marker
        self.assertFalse(D.variant_ok_s(base, t1 + 'int x;\n', 'v01'))                         # text after scsi_slave
        self.assertFalse(D.variant_ok_s(base, t1.replace('scsi_config(tran, ctlr)', 'scsi_config(tran,ctlr)'), 'v01'))   # text before
        self.assertFalse(D.variant_ok_s(base, base, 'v01'))                                    # no marker
        self.assertFalse(D.variant_ok_s(base, base.replace('{\n\tstruct sc_pkt', '{\n\t/* plan 978 v01 */\n\tstruct sc_pkt'), 'v01'))  # marker only
        self.assertFalse(D.variant_ok_s(base, base + ' ', 'v00'))

    def test_p03_baseline(self):
        """plan 978.8 rows 36-37: the S1 judgement and the _scsi_slave word differences of the p03 object."""
        import macho_obj
        import m5_sparc_probe as P
        from m5_sparc_vmkern import obj_symbols
        O = P.OrigImg('sparc')
        d = open(D.P03_OBJ, 'rb').read()
        ob = macho_obj.parse(d)
        self.assertEqual(D.word_diffs_s(O, d, ob), [8, 36, 156, 164, 248, 304, 380, 448, 472, 488, 500, 504, 508, 512, 528, 584])
        on = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
        im = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
        g = D.SCCM.gates(ob, obj_symbols(ob), 'scsi_config', on, im)
        self.assertTrue(D.SCCM.gate_ok(g))
        self.assertTrue(D.SCCM.original_ok(O))


if __name__ == '__main__':
    unittest.main()
