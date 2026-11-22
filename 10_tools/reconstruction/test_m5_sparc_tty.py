#!/usr/bin/env python3
"""tests of m5_sparc_tty.py (plan 913): edit texts against texts built here, arm stripping (plan 824 arms kept), the SPARC view,
anchors, the symbol gate, the judgment branches and the choice."""
import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, '..', '..'))
import m5_sparc_tty as V

with open(V.MAIN, encoding='latin1') as _f:
    MAIN = _f.read()
T = 'plan 913 (SPARC)'
E, F = '#else\t/* ' + T + ' */', '#endif\t/* ' + T + ' */'


def build(vid):
    """the edited text built here line by line (independent of V.edit)."""
    L = MAIN.split('\n')
    cc = {'c04': '#define\tCCEQ(v, c)\t((u_char)(c) == (u_char)(v) && (u_char)(c) != 0377)'}.get(
        vid, '#define\tCCEQ(v, c)\t((u_char)(c) != 0377 && (u_char)(c) == (u_char)(v))')
    st = {'c02': None, 'c03': '\t\t     ((u_char)tp->t_stopc != 0377 && (u_char)tp->t_startc == (u_char)tp->t_stopc)))'}.get(
        vid, '\t\t     CCEQ(tp->t_startc, tp->t_stopc)))')
    out = []
    for i, l in enumerate(L, 1):
        if i == 975:
            out += ['#if\tsparc\t/* ' + T + ': the SPARC original compares the special characters as unsigned bytes */', cc, E, l, F]
        elif i in (1068, 1121) and st:
            out += ['#if\tsparc\t/* ' + T + ': the SPARC original tests t_stopc first, unsigned */', st, E, l, F]
        else:
            out.append(l)
    return '\n'.join(out)


class T913(unittest.TestCase):
    def test_edit_equals_built(self):
        for v in V.VIDS:
            t, m = V.edit(MAIN, v)
            self.assertEqual(t, build(v), v)
            back, _ = V.strip_arms(t, 'sparc', V.TAG)
            self.assertEqual(back, MAIN)
            self.assertEqual(t.count(V.TAG), 3 if v == 'c02' else 9)
            self.assertEqual(t.count('plan 824 (183.34)'), 8)
            self.assertTrue(all(l.startswith(('#if\tsparc', '#else\t', '#endif\t')) for l in t.split('\n') if V.TAG in l))
            self.assertEqual(t.split('\n')[m[1436] - 1], MAIN.split('\n')[1435])

    def test_sparc_view(self):
        for v in V.VIDS:
            s = V.sparc_view(V.edit(MAIN, v)[0])
            cc = [l for l in s if l.startswith('#define\tCCEQ')]
            self.assertEqual(len(cc), 1)
            self.assertNotIn('(char)', cc[0])
            self.assertEqual(sum(1 for l in s if 'tp->t_startc == tp->t_stopc' in l), 2 if v == 'c02' else 0)
            self.assertEqual(sum(1 for l in s if l == '\t\t     CCEQ(tp->t_startc, tp->t_stopc)))'), 2 if v in ('c01', 'c04') else 0)
            self.assertEqual(len(s), len(MAIN.split('\n')))

    def test_anchor_rejection(self):
        with self.assertRaises(AssertionError):
            V.edit(MAIN.replace('(char)(c) == (char)(v))', '(char)(c) == (char) (v))'), 'c01')
        with self.assertRaises(AssertionError):
            V.edit(MAIN, 'c05')
        with self.assertRaises(AssertionError):
            V.edit(V.edit(MAIN, 'c01')[0], 'c01')

    def test_symbol_gate(self):
        c = ([('_u%d' % i, 'UNDF', None, True, 0) for i in range(42)] + [('_t%d' % i, 'SECT', '__text', True, 4 * i) for i in range(40)]
             + [('_c%d' % i, 'COMMON', None, True, 8) for i in range(13)] + [('_d%d' % i, 'SECT', '__data', True, 64 * i) for i in range(6)]
             + [('_ntys', 'SECT', '__bss', False, 0)])
        self.assertEqual(len(c), 102)
        self.assertTrue(V.symbol_gate(c, list(c))['ok'])
        self.assertTrue(V.symbol_gate(c, [x if x[0] != '_t3' else ('_t3', 'SECT', '__text', True, 999) for x in c])['ok'])
        for bad in ([x if x[0] != '_d2' else ('_d2', 'SECT', '__data', True, 4) for x in c],
                    [x if x[0] != '_c1' else ('_c1', 'COMMON', None, True, 16) for x in c],
                    [x if x[0] != '_ntys' else ('_ntys', 'SECT', '__bss', True, 0) for x in c],
                    c + [('_t1', 'SECT', '__text', True, 4)], c[:-1], c + [('_x', 'UNDF', None, True, 0)]):
            self.assertFalse(V.symbol_gate(c, bad)['ok'])

    def good(self):
        fs, o = [], 0
        for n, s in V.ORIG_FUNCS:
            fs.append(dict(names=[n], section='__TEXT,__text', range=[o, o + s], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0))
            o += s
        return dict(run_ok=True, compiled=True, stderr_ok=True, symbols_ok=True, sections=[list(x) for x in V.SECTIONS],
                    l1=dict(verdict='OBJECT_MATCH', reasons=[]),
                    placements={'__TEXT,__text': hex(V.TEXT0), '__DATA,__data': '0xf010b5a0', '__DATA,__bss': '0xf012f200'},
                    text_places=list(V.TEXT_PLACES), functions=fs, global_ok=True)

    def test_judge(self):
        g = self.good()
        self.assertEqual(V.judge(**g)['status'], 'supported')
        h = self.good(); h['l1'] = dict(verdict='NOT_MATCH', reasons=list(V.BSS_ONLY)); h['functions'][16]['verdict'] = 'MATCH_UNVERIFIED'; h['functions'][16]['refs_unverified'] = 2
        r = V.judge(**h)
        self.assertEqual((r['status'], r['text_data_supported'], r['bss_only_unverified']), ('text and data supported, bss unverified', True, True))
        for k, v, st in (('global_ok', False, 'invalid'), ('run_ok', False, 'invalid'), ('compiled', False, 'compile failed'),
                         ('stderr_ok', False, 'invalid'), ('symbols_ok', False, 'invalid'),
                         ('l1', dict(verdict='NOT_MATCH', reasons=['__TEXT,__text: fail']), 'not supported'),
                         ('l1', dict(verdict='NOT_MATCH', reasons=list(V.BSS_ONLY) + ['x']), 'not supported'),
                         ('sections', [['__TEXT', '__text', 19632], ['__DATA', '__data', 810], ['__DATA', '__bss', 4]], 'not supported'),
                         ('text_places', sorted(list(V.TEXT_PLACES)[:-1] + [('_ttysetspec', 4)]), 'not supported'),
                         ('placements', {'__TEXT,__text': None, '__DATA,__data': '0xf010b5a0'}, 'not supported'),
                         ('placements', {'__TEXT,__text': hex(V.TEXT0), '__DATA,__data': None}, 'not supported'),
                         ('functions', g['functions'][:39], 'not supported')):
            h = self.good(); h[k] = v
            self.assertEqual(V.judge(**h)['status'], st, k)
        for f, val in (('bytes', 1), ('refs_differ', 1), ('section', '__DATA,__data')):
            h = self.good(); h['functions'][18][f] = val
            self.assertEqual(V.judge(**h)['status'], 'not supported', f)
        h = self.good(); h['functions'][16], h['functions'][17] = h['functions'][17], h['functions'][16]
        self.assertEqual(V.judge(**h)['status'], 'not supported')

    def test_choose(self):
        rows = {'c01': dict(text_data_supported=False), 'c02': dict(text_data_supported=True), 'c04': dict(text_data_supported=True)}
        self.assertEqual(V.choose(rows, True), ['c04', 'c02'])
        self.assertEqual(V.choose(rows, False), [])


if __name__ == '__main__':
    unittest.main()
