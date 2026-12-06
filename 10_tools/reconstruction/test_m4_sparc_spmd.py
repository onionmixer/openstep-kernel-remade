#!/usr/bin/env python3
"""test_m4_sparc_spmd.py -- plan 982 (D307): tests of m4_sparc_spmd.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_spmd as D
import m4_sparc_ckd as CKD

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

DUMPTXT = '''
;; Function scsi_rname

(note 1 0 2 "" NOTE_INSN_DELETED)

(insn 9 2 10 (set (reg:SI 108)
        (high:SI (symbol_ref:SI ("_scsi_name_buf")))) -1 (nil)
    (nil))

(insn 20 9 21 (sequence[
            (jump_insn/u 13 9 14 (set (pc)
                    (if_then_else (ne (reg:CC 0 %g0)
                            (const_int 0))
                        (label_ref/s 30)
                        (pc))) -1 (nil)
                (nil))
            (insn/s 14 13 15 (set (reg:SI 24 %i0)
                    (lo_sum:SI (reg:SI 24 %i0)
                        (symbol_ref:SI ("_scsi_name_buf")))) -1 (nil)
                (nil))
        ] ) -1 (nil)
    (nil))

(barrier 21 20 30)

(code_label 30 21 31 4 "")

(call_insn 31 30 32 (parallel[ (set (reg:SI 8 %o0) (call (mem:SI (symbol_ref:SI ("_sprintf"))) (const_int 0))) ] ) -1 (nil) (nil))

;; Function scsi_mname

(note 1 0 2 "" NOTE_INSN_DELETED)
'''


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_lines(self):
        for d, nn in (('d01', '05'), ('d02', '02')):
            comp = D.compile_line(d)
            w = comp.split()
            r = D.dump_line_s(comp, d).split()
            self.assertEqual(r[:2], ['RUNIN', 'stage/' + d])
            self.assertEqual(r[-4:], ['-c', '@R/src/src/bsd/dev/sparc/scsi_subr.c', '-o', '@R/stage/%s/scsi_subr.o' % d])
            g = r.index('-g')
            self.assertEqual(r[g - 13:g], CKD.DFLAGS)
            self.assertEqual(len(r), len(w) + 1 + 13)
            self.assertEqual(sum(1 for x in r if '@R' in x), 14)
            rest = [x for x in r[2:] if x not in CKD.DFLAGS]
            self.assertEqual([i for i in range(len(rest)) if rest[i] != w[1:][i]],
                             [i for i, x in enumerate(w[1:]) if x.startswith('-Isrc/') or w[i] in ('-imacros', '-c', '-o')])
            self.assertEqual(w[-1], 'stage/P982p%s__S__scsi_subr.o' % nn)
        c = D.compile_line('d01')
        with self.assertRaises(AssertionError):
            D.dump_line_s(c, 'd02')                                            # the other run's output name
        with self.assertRaises(AssertionError):
            D.dump_line_s(c.replace(' -g ', ' -g -dr '), 'd01')
        with self.assertRaises(AssertionError):
            D.dump_line_s(c.replace(' -imacros ', ' '), 'd01')
        with self.assertRaises(AssertionError):
            D.dump_line_s(c.replace('scsi_subr.c', 'scsi_subx.c'), 'd01')

    def test_function_text(self):
        t = D.function_text(DUMPTXT, 'scsi_rname')
        self.assertTrue(t.startswith(';; Function scsi_rname') and 'scsi_mname' not in t and '_sprintf' in t)
        with self.assertRaises(AssertionError):
            D.function_text(DUMPTXT + DUMPTXT, 'scsi_rname')
        with self.assertRaises(AssertionError):
            D.function_text(DUMPTXT, 'scsi_dname')

    def test_order(self):
        o = D.order(D.function_text(DUMPTXT, 'scsi_rname'))
        self.assertEqual(o, ['note 1 NOTE_INSN_DELETED', 'insn 9', 'insn 20 sequence', '  jump_insn/u 13 -> 30', '  insn/s 14', 'barrier 21',
                             'code_label 30', 'call_insn 31'])

    def test_highs(self):
        recs = CKD.parse_dump(D.function_text(DUMPTXT, 'scsi_rname'))
        h = D.highs(recs)
        self.assertEqual([u for u, k, x in h], [9, 20])
        self.assertTrue('(high:SI' in h[0][2] and 'lo_sum' in h[1][2])

    def test_reg_lines(self):
        t = 'x\nRegister 108 used 2 times across 3 insns.\n;; 108 conflicts: 24 8\n;; 108 preferences: 24\n;; Register dispositions:\n108 in 24  109 in 8\n;; other\n'
        self.assertEqual(D.reg_lines(t), ['Register 108 used 2 times across 3 insns.', ';; 108 conflicts: 24 8', ';; 108 preferences: 24',
                                          ';; Register dispositions:', '108 in 24  109 in 8'])

    def test_stabs(self):
        here = D.ABS_PREFIX + 'm4p982-d01/src/' + D.REL
        a = [(here, 100, 1, 0, 0), ('x', 36, 1, 0, 8)]
        b = [('src/' + D.REL, 100, 1, 0, 0), ('x', 36, 1, 0, 8)]
        r = D.stabs_compare(a, b, 'm4p982-d01')
        self.assertTrue(r['equal_after_path'])
        self.assertEqual((r['only_here'], r['only_base']), ([a[0]], [b[0]]))
        self.assertFalse(D.stabs_compare(a, b, 'm4p982-d02')['equal_after_path'])           # another run's path is not renamed
        self.assertFalse(D.stabs_compare([a[0], ('x', 36, 1, 0, 12)], b, 'm4p982-d01')['equal_after_path'])   # a value differs

    def test_bases(self):
        self.assertEqual(list(D.BASES), ['d01', 'd02'])
        self.assertEqual((D.BASES['d01']['nn'], D.BASES['d02']['nn']), ('05', '02'))
        self.assertTrue(D.BASES['d01']['obj_sha'].startswith('dd7b536c') and D.BASES['d02']['obj_sha'].startswith('a8365ef8'))
        for d in D.BASES:
            D.base_check(d)


    def test_vtext(self):
        base = open(D.BASES['d02']['src']).read()
        self.assertEqual(D.vtext(base, 'v00'), base)
        L = base.split('\n')
        r = L.index('scsi_rname(reason)'); m = L.index('scsi_mname(msg)')
        self.assertEqual(L[r + 1:r + 3], ['\tu_char reason;', '{'])
        self.assertEqual(L[m + 1:m + 3], ['\tu_char msg;', '{'])
        for v, line in (('v01', '\tchar *s;'), ('v02', '\textern int sprintf();'), ('v03', '\t/* no declaration */')):
            want = L[:m + 3] + [line, ''] + L[m + 3:]
            want = want[:r + 3] + ['\t/* plan 982 %s */' % v, line, ''] + want[r + 3:]
            self.assertEqual(D.vtext(base, v), '\n'.join(want))
            self.assertTrue(D.variant_ok(base, '\n'.join(want), v))
            self.assertFalse(D.variant_ok(base, '\n'.join(want), 'v00'))
            bad = '\n'.join(want).replace('"ABORT TAG",', '"ABORT  TAG",')        # an edit in a table between the functions
            self.assertFalse(D.variant_ok(base, bad, v))
        self.assertRaises(AssertionError, D.vtext, D.vtext(base, 'v01'), 'v02')     # a marked text is not a base

    def test_batch_lines(self):
        comp = D.compile_line('d02')
        runs, exps = D.batch_lines(comp, 'v01')
        d02 = D.dump_line_s(comp, 'd02')
        for v, l in zip(D.BATCH['v01'], runs):
            self.assertEqual(l, d02.replace('RUNIN stage/d02 ', 'RUNIN stage/%s ' % v).replace('@R/src/' + D.REL, '@R/src/' + D.VREL(v))
                             .replace('@R/stage/d02/', '@R/stage/%s/' % v))
            self.assertEqual(l.count(D.VREL(v)), 1)
        self.assertEqual(exps, ['EXPECT %s/scsi_subr.o' % v for v in ('v00', 'v01', 'v02', 'v03')])
        self.assertRaises(AssertionError, D.dump_line_s, comp, 'v01', 'd02', '../x.c')

    def test_word_diffs_p05(self):
        import macho_obj
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        po = os.path.join(ROOT, '08_build/runs/m4p982-sparc-p05/out/P982p05__S__scsi_subr.o')
        d = open(po, 'rb').read()
        w = D.word_diffs(O, d, macho_obj.parse(d))
        self.assertEqual(w['_scsi_rname'], dict(plain=[], register_fields=[36, 40]))       # plan 982.5 (p05)
        self.assertEqual(w['_scsi_mname'], dict(plain=[44], register_fields=[48, 52, 60, 64]))
        self.assertEqual((0xf00b9394 - D.TEXT0, 0xf00b93d8 - D.TEXT0), (1164, 1232))
        self.assertIsNone(D.word_diffs(O, d[:0] + d, dict(macho_obj.parse(d), sections=[dict(s, size=s['size'] + 4) if s['sectname'] == '__text' else s
                                                                                          for s in macho_obj.parse(d)['sections']])))

    def test_bss_relocs(self):
        import macho_obj
        d = open(D.BASES['d02']['obj'], 'rb').read()
        self.assertEqual(D.bss_relocs(macho_obj.parse(d)), 8)                                # 4 HI22 + 4 LO10 (plan 982.8 row 38)

    def test_vbody(self):
        base = open(D.BASES['d02']['src']).read()
        L = base.split('\n')
        r = L.index('scsi_rname(reason)'); m = L.index('scsi_mname(msg)')
        re_ = L.index('}', r); me = L.index('}', m)
        self.assertEqual((r + 1, re_ + 1, m + 1, me + 1), (289, 296, 327, 336))          # source lines of the p02 text
        self.assertEqual(D.vtext(base, 'v10'), base)
        RINV = ['\tif (reason > 20) {', '\t\tsprintf(scsi_name_buf, "<unkown reason 0x%x>", reason);', '\t\treturn (scsi_name_buf);', '\t}']
        MSP = ['sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg);', 'return (scsi_name_buf);']
        want = {
            'v11': (RINV + ['\treturn (scsi_reason_names[reason]);'],
                    ['\tif (msg <= 17)', '\t\treturn (scsi_msg_names[msg]);', '\telse if ((msg & 0x98) != 0x80) {', '\t\t' + MSP[0], '\t\t' + MSP[1], '\t}',
                     '\treturn ("IDENTIFY");']),
            'v12': (RINV[:3] + ['\t} else', '\t\treturn (scsi_reason_names[reason]);'],
                    ['\tif (msg <= 17)', '\t\treturn (scsi_msg_names[msg]);', '\telse if ((msg & 0x98) != 0x80) {', '\t\t' + MSP[0], '\t\t' + MSP[1],
                     '\t} else', '\t\treturn ("IDENTIFY");']),
            'v13': (L[r + 3:re_],
                    ['\tif (msg > 17) {', '\t\tif ((msg & 0x98) == 0x80)', '\t\t\treturn ("IDENTIFY");', '\t\t' + MSP[0], '\t\t' + MSP[1], '\t}',
                     '\treturn (scsi_msg_names[msg]);']),
            'v14': (L[r + 3:re_],
                    ['\tif (msg > 17) {', '\t\tif ((msg & 0x98) != 0x80) {', '\t\t\t' + MSP[0], '\t\t\t' + MSP[1], '\t\t}', '\t\treturn ("IDENTIFY");', '\t}',
                     '\treturn (scsi_msg_names[msg]);'])}
        for v, (rb, mb) in want.items():
            w = L[:r + 3] + ['\t/* plan 982 %s */' % v] + rb + L[re_:m + 3] + mb + L[me:]
            self.assertEqual(D.vtext(base, v), '\n'.join(w), v)
            self.assertTrue(D.variant_ok(base, '\n'.join(w), v))
            self.assertFalse(D.variant_ok(base, '\n'.join(w).replace('"ABORT TAG",', '"ABORT  TAG",'), v))     # a table between the bodies
            self.assertFalse(D.variant_ok(base, '\n'.join(w).replace('/* plan 982 %s */' % v, '/* plan 982 v19 */'), v))   # wrong marker
        self.assertRaises(AssertionError, D.vtext, base + base, 'v11')                       # a doubled head
        self.assertRaises(AssertionError, D.vtext, base.replace('scsi_mname(msg)', 'scsi_mname(m)'), 'v11')   # a missing head
        self.assertRaises(AssertionError, D.vtext, base.replace('\tif (msg <= 17)', '\tif (msg < 18)'), 'v13')  # not the p02 body
        cut = base[:base.index('scsi_mname(msg)')] + 'scsi_mname(msg)\n\tu_char msg;\n{\n\treturn (0);'      # no terminator after the head
        self.assertRaises((AssertionError, ValueError), D.vtext, cut, 'v11')
        self.assertEqual((D.BATCH['v02'][0], D.DEC['v02'], D.DEC['v01']), ('v10', 'D308', 'D307'))

    def test_v03(self):
        base = open(D.BASES['d02']['src']).read()
        L = base.split('\n')
        r = L.index('scsi_rname(reason)'); m = L.index('scsi_mname(msg)')
        re_ = L.index('}', r); me = L.index('}', m)
        self.assertEqual(D.BATCH['v03'], ['v20', 'v21', 'v22', 'v23'])
        self.assertEqual(D.DEC['v03'], 'D309')
        self.assertEqual(D.vtext(base, 'v20').encode('latin1'), open(D.BASES['d02']['src'], 'rb').read())
        RINV = ['\tif (reason > 20) {', '\t\tsprintf(scsi_name_buf, "<unkown reason 0x%x>", reason);', '\t\treturn (scsi_name_buf);', '\t}',
                '\treturn (scsi_reason_names[reason]);']
        FMT = 'sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg)'
        T17 = ['\tif (msg <= 17)', '\t\treturn (scsi_msg_names[msg]);']
        want = {'v21': T17 + ['\tif ((msg & 0x98) != 0x80)', '\t\tgoto unknown;', '\treturn ("IDENTIFY");', 'unknown:', '\t' + FMT + ';',
                              '\treturn (scsi_name_buf);'],
                'v22': T17 + ['\treturn ((msg & 0x98) == 0x80 ? "IDENTIFY" :', '\t    (' + FMT + ', scsi_name_buf));'],
                'v23': ['\treturn (msg <= 17 ? scsi_msg_names[msg] :', '\t    (msg & 0x98) == 0x80 ? "IDENTIFY" :', '\t    (' + FMT + ', scsi_name_buf));']}
        for v, mb in want.items():
            w = L[:r + 3] + ['\t/* plan 982 %s */' % v] + RINV + L[re_:m + 3] + mb + L[me:]
            self.assertEqual(D.vtext(base, v), '\n'.join(w), v)
            self.assertFalse(D.variant_ok(base, '\n'.join(w).replace('unknown:', ' unknown:'), v) and v == 'v21')
            self.assertFalse(D.variant_ok(base, '\n'.join(w).replace('"SIMPLE QUEUE TAG",', '"SIMPLE QUEUE  TAG",'), v))
        runs, exps = D.batch_lines(D.compile_line('d02'), 'v03')
        self.assertEqual([l.split(' ')[:2] for l in runs], [['RUNIN', 'stage/%s' % v] for v in D.BATCH['v03']])
        self.assertEqual(exps, ['EXPECT %s/scsi_subr.o' % v for v in D.BATCH['v03']])
        self.assertTrue(all(l.count('@R/src/src/m4probe982/%s/scsi_subr.c' % v) == 1 for v, l in zip(D.BATCH['v03'], runs)))

    def test_v04(self):
        base = open(D.BASES['d02']['src']).read()
        L = base.split('\n')
        r = L.index('scsi_rname(reason)'); m = L.index('scsi_mname(msg)')
        re_ = L.index('}', r); me = L.index('}', m)
        self.assertEqual((D.BATCH['v04'], D.DEC['v04']), (['v30', 'v31', 'v32'], 'D310'))
        self.assertEqual(D.vtext(base, 'v30').encode('latin1'), open(D.BASES['d02']['src'], 'rb').read())
        RINV = ['\tif (reason > 20) {', '\t\tsprintf(scsi_name_buf, "<unkown reason 0x%x>", reason);', '\t\treturn (scsi_name_buf);', '\t}',
                '\treturn (scsi_reason_names[reason]);']
        ARM = '\t    (sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg), scsi_name_buf) :'
        want = {'v31': ['\tif (msg <= 17)', '\t\treturn (scsi_msg_names[msg]);', '\treturn ((msg & 0x98) != 0x80 ?', ARM, '\t    "IDENTIFY");'],
                'v32': ['\treturn (msg <= 17 ? scsi_msg_names[msg] :', '\t    ((msg & 0x98) != 0x80 ?', ARM, '\t    "IDENTIFY"));']}
        for v, mb in want.items():
            w = L[:r + 3] + ['\t/* plan 982 %s */' % v] + RINV + L[re_:m + 3] + mb + L[me:]
            self.assertEqual(D.vtext(base, v), '\n'.join(w), v)
            self.assertFalse(D.variant_ok(base, '\n'.join(w).replace('"CLEAR QUEUE",', '"CLEAR  QUEUE",'), v))
        comp = D.compile_line('d02')
        runs, exps = D.batch_lines(comp, 'v04')
        d02 = D.dump_line_s(comp, 'd02')
        for v, l in zip(D.BATCH['v04'], runs):
            self.assertEqual(l, d02.replace('RUNIN stage/d02 ', 'RUNIN stage/%s ' % v).replace('@R/src/' + D.REL, '@R/src/' + D.VREL(v))
                             .replace('@R/stage/d02/', '@R/stage/%s/' % v))
        self.assertEqual(exps, ['EXPECT %s/scsi_subr.o' % v for v in D.BATCH['v04']])

if __name__ == '__main__':
    unittest.main(verbosity=2)
