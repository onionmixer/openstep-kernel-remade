#!/usr/bin/env python3
"""tests of m5_sparc_tty2.py (plan 914): edit texts against texts built here, the ttread arm against the plan 914 exploration text,
arm stripping, the SPARC view per part, anchors and the choice."""
import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, '..', '..'))
import m5_sparc_tty2 as V

with open(V.MAIN, encoding='latin1') as _f:
    MAIN = _f.read()
T = 'plan 914 (SPARC)'
E, F = '#else\t/* ' + T + ' */', '#endif\t/* ' + T + ' */'
H = lambda s: '#if\tsparc\t/* ' + T + ': ' + s + ' */'


def build(vid):
    """the edited text built here line by line (independent of V.edit)."""
    p = V.PARTS[vid]
    L = MAIN.split('\n')
    with open('scratch/p914/_ttread_arm.out') as f:
        arm = f.read().split('\n')[1:52]
    if '2' in p:
        arm = [x.replace('} else if (tp->t_rawq.c_cc > lastcc) {', '} else if (lastcc < tp->t_rawq.c_cc) {') for x in arm]
    if 'r' in p:
        arm = [x.replace('\t\tint slp;', '\t\tregister int slp;') for x in arm]
    out, i = [], 1
    while i <= len(L):
        l = L[i - 1]
        if i == 975:
            out += [H('the SPARC original compares the special characters as unsigned bytes'),
                    '#define\tCCEQ(v, c)\t((u_char)(c) != 0377 && (u_char)(c) == (u_char)(v))', E, l, F]
        elif i in (1068, 1121):
            out += [H('the SPARC original tests t_stopc first, unsigned'), '\t\t     CCEQ(tp->t_startc, tp->t_stopc)))', E, l, F]
        elif i == 1194 and 'N' in p:
            out += [H('the SPARC original has the notspecial lines here'), '\t{', '\t\tif (t_flags&(RAW|CBREAK))', '\t\t\tgoto cbreak;', '\t\tgoto putit;', '\t}', E, l, F]
        elif i == 1282 and 'N' in p:
            out += [H('no notspecial label in the SPARC original'), E, l, F]
        elif i == 1689 and any(x in p for x in 'R2r'):
            out += [H('the SPARC original keeps the remaining time in its own variable')] + arm + [E] + L[1688:1735] + [F]
            i = 1736
            continue
        elif i == 1962 and 'W' in p:
            out += [H('the SPARC original assigns the ttyoutput result to c'), '\t\t\t\twhile ((c = ttyoutput(c, tp)) >= 0) {', E, l, F]
        elif i == 1962 and 'w' in p:
            out += [H('the SPARC original assigns the ttyoutput result to c'), '\t\t\t\tif ((c = ttyoutput(c, tp)) >= 0) {\t/* plan 245 */', E, l, F]
        else:
            out.append(l)
        i += 1
    return '\n'.join(out)


class T914(unittest.TestCase):
    def test_edit_equals_built(self):
        for v in V.VIDS:
            t, m = V.edit(MAIN, v)
            self.assertEqual(t, build(v), v)
            self.assertEqual(V.strip_arms(t, 'sparc', V.TAG)[0], MAIN)
            self.assertEqual(t.count('plan 824 (183.34)'), 8)
            self.assertTrue(all(l.startswith(('#if\tsparc', '#else\t', '#endif\t')) for l in t.split('\n') if V.TAG in l))
            self.assertEqual(t.split('\n')[m[1962] - 1], MAIN.split('\n')[1961])

    def test_sparc_view_parts(self):
        for v in V.VIDS:
            p = V.PARTS[v]
            s = V.sparc_view(V.edit(MAIN, v)[0])
            self.assertEqual(sum(1 for l in s if l == 'notspecial:'), 0 if 'N' in p else 1)
            self.assertEqual(sum(1 for l in s if l == '\t\tgoto notspecial;'), 0 if 'N' in p else 1)
            self.assertEqual(sum(1 for l in s if 'time -=' in l), 0 if any(x in p for x in 'R2r') else 2)
            self.assertEqual(sum(1 for l in s if 'slp' in l), 9 if any(x in p for x in 'R2r') else 0)
            self.assertEqual(sum(1 for l in s if l == '\t\t\t} else if (tp->t_rawq.c_cc > lastcc) {'), 1 if ('R' in p or 'r' in p) else 0)
            self.assertEqual(sum(1 for l in s if l == '\t\tregister int slp;'), 1 if 'r' in p else 0)
            self.assertEqual(sum(1 for l in s if 'c = ttyoutput(c, tp)' in l), 1 if ('W' in p or 'w' in p) else 0)
            self.assertEqual(sum(1 for l in s if l.startswith('#define\tCCEQ') and '(char)' not in l), 1)

    def test_anchor_rejection(self):
        with self.assertRaises(AssertionError):
            V.edit(MAIN.replace('notspecial:', 'notspecial :'), 'e01')
        with self.assertRaises(AssertionError):
            V.edit(MAIN.replace('\t\t\t} else if (lastcc < tp->t_rawq.c_cc)', '\t\t\t} else if (lastcc<tp->t_rawq.c_cc)'), 'e03')
        with self.assertRaises(AssertionError):
            V.edit(MAIN, 'e08')
        with self.assertRaises(AssertionError):
            V.edit(V.edit(MAIN, 'e01')[0], 'e01')

    def test_choose(self):
        rows = {'e02': dict(text_data_supported=True), 'e05': dict(text_data_supported=True), 'e06': dict(text_data_supported=True)}
        self.assertEqual(V.choose(rows, True), ['e06', 'e05'])
        self.assertEqual(V.choose(rows, False), [])

    def test_changes_915(self):                                   # plan 915
        import json
        R = '09_validation/reconstruction/'
        ch = [json.load(open(R + 'm5-sparc-%s-adopt-20261116.json' % k))['summary']['object_match']['changed'] for k in ('vfs', 'mloader', 'kmsg', 'kexit', 'dlabel', 'vtrip')]
        c = V.changes_915(*ch)
        self.assertEqual(len(c), 23)
        self.assertEqual(c[-1], {'V815__L2_313__if_vtrip.o': ['NOT_MATCH', 'OBJECT_MATCH']})
        with self.assertRaises(AssertionError):
            V.changes_915(*(ch[:5] + [{'V815__L2_313__if_vtrip.o': ['NOT_MATCH', 'NOT_MATCH']}]))

    def test_cbi_and_candidates_915(self):                        # plan 915
        base = {'k%d' % i for i in range(27)}
        self.assertEqual(V.cbi_915(base, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='NOT_MATCH')), 'tty'), base | {'tty'})
        self.assertEqual(V.cbi_915(base, dict(classification='NOT_MATCH', l1=dict(verdict='NOT_MATCH')), 'tty'), base)
        with self.assertRaises(AssertionError):
            V.cbi_915(base, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='OBJECT_MATCH')), 'tty')
        with self.assertRaises(AssertionError):
            V.cbi_915(base | {'tty'}, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='NOT_MATCH')), 'tty')
        o26 = [(i * 8, i * 8 + 4, 'k%d' % i) for i in range(26)]
        fs = dict(classification='CODE+BSS_INFERRED', bss=dict(candidate=['0x1000', '0x1010']))
        self.assertEqual(V.bss_candidates915(o26, fs, 'k26', base, 'tty')[-1], (0x1000, 0x1010, 'k26'))
        for bad in ((o26[:25], fs, 'k26', base, 'tty'), (o26, fs, 'k25', base, 'tty'), (o26, fs, 'k26', base, 'k3'), (o26, fs, 'k26', base - {'k1'}, 'tty'),
                    (o26, dict(fs, classification='NOT_MATCH'), 'k26', base, 'tty')):
            with self.assertRaises(AssertionError):
                V.bss_candidates915(*bad)

    def test_provenance_ok915(self):                              # plan 915
        rows = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n')]
        cr = [r for r in rows if r[0] == V.MAIN][0]
        orow = [r for r in rows if r[0] == V.OVL_FILE]
        cs, ms, osha = V.sha(V.MAIN), V.sha(V.MAIN07), V.sha(V.OVL_FILE)
        self.assertTrue(V.provenance_ok915(orow, cs, ms, osha, cr))
        self.assertFalse(V.provenance_ok915(orow + orow, cs, ms, osha, cr))
        for i, f in ((1, lambda s: 'nextmach'), (2, lambda s: s.replace('D230', 'D23x')), (2, lambda s: s.replace('D187', 'D18x')), (3, lambda s: s.replace(':1630', ':1631')),
                     (4, lambda s: s[:-1]), (5, lambda s: s.replace('plan 915 (D230)', 'plan 915')), (5, lambda s: s.replace('sparc-tty.diff', 'x.diff')),
                     (6, lambda s: s.split('; ')[0])):
            bad = list(orow[0]); bad[i] = f(bad[i])
            self.assertFalse(V.provenance_ok915([bad], cs, ms, osha, cr), i)
        self.assertFalse(V.provenance_ok915(orow, cs, ms, '0' * 64, cr))
        self.assertFalse(V.provenance_ok915(orow, ms, cs, osha, cr))


if __name__ == '__main__':
    unittest.main()
