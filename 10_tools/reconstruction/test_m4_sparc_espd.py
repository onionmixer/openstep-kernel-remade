#!/usr/bin/env python3
"""test_m4_sparc_espd.py -- plan 984.6 (D315): tests of m4_sparc_espd.py (dump line from the real p18 compile line, negative cases,
the pinned base, record order on a small dump text)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_espd as D

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

DUMPTXT = '''
;; Function esp_link_start

(insn 9 2 10 (set (reg:SI 9 %o1)
        (high:SI (symbol_ref:SI ("LC0")))) -1 (nil)
    (nil))

(insn 20 9 21 (sequence[
            (jump_insn/u 13 9 14 (set (pc) (if_then_else (ne (reg:CC 0 %g0) (const_int 0)) (label_ref/s 30) (pc))) -1 (nil)
                (nil))
            (insn/s 14 13 15 (set (reg:SI 8 %o0) (reg:SI 10 %o2)) -1 (nil)
                (nil))
        ] ) -1 (nil)
    (nil))

(code_label 30 21 31 4 "")

;; Function esp_handle_cmd_done

(note 1 0 2 "" NOTE_INSN_DELETED)
'''


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)

    def test_base_and_line(self):
        D.base_check('d01')
        comp = D.compile_line('d01')
        line = D.dump_line_s(comp, 'd01')
        w, o = comp.split(), line.split()
        self.assertEqual(o[:2], ['RUNIN', 'stage/d01'])
        self.assertEqual(len(o), len(w) + 1 + 13)
        self.assertEqual(o[o.index('-c') + 1], '@R/src/src/bsd/dev/sparc/esp.c')
        self.assertEqual(o[-2:], ['-o', '@R/stage/d01/esp.o'])
        g = o.index('-g')
        self.assertEqual(o[g - 13:g], D.DFLAGS)
        self.assertEqual(sum(1 for x in o if '@R' in x), 14)
        rest = [x for x in o[2:] if '@R' not in x and x not in D.DFLAGS]
        self.assertEqual(rest, [x for x in w[1:] if not (x.startswith('-Isrc/') or x.startswith('src/') or x.startswith('stage/'))])

    def test_negative(self):
        comp = D.compile_line('d01')
        for bad in (comp.replace(' -g ', ' -g -dr ', 1), comp.replace(' -c ', ' -M -c ', 1), comp.replace('RUN ', 'RUNIN x ', 1),
                    comp.replace(' -o stage/P984p18__E__esp.o', ' -o stage/other.o')):
            with self.assertRaises(AssertionError):
                D.dump_line_s(bad, 'd01')

    def test_order_highs(self):
        ft = D.function_text(DUMPTXT, 'esp_link_start')
        self.assertEqual([x.strip() for x in D.order(ft)], ['insn 9', 'insn 20 sequence', 'jump_insn/u 13 -> 30', 'insn/s 14', 'code_label 30'])
        self.assertEqual(D.order(ft)[2], '  jump_insn/u 13 -> 30')
        with self.assertRaises(AssertionError):
            D.function_text(DUMPTXT, 'esp_attach')

    def test_constants(self):
        self.assertEqual(D.FUNCS, ('esp_link_start', 'esp_handle_cmd_done', 'esp_handle_msg_out', 'esp_attach', 'esp_handle_unknown'))
        self.assertEqual(len(D.PASSES), 13)
        self.assertEqual(D.RID('d01'), 'm4p984-d01')


if __name__ == '__main__':
    unittest.main()
