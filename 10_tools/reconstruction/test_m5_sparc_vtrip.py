#!/usr/bin/env python3
"""tests of m5_sparc_vtrip.py (plan 911): edit texts against texts built here, arm stripping, the SPARC definition order,
stderr line mapping, anchors, the symbol gate, the judgment branches and the choice."""
import os, sys, re, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, '..', '..'))
import m5_sparc_vtrip as V

MAIN = open(V.MAIN, encoding='latin1').read()
T = 'plan 911 (SPARC)'


def build(vid):
    """the edited text built here line by line (independent of V.edit)."""
    L = MAIN.split('\n')
    out = []
    for i, l in enumerate(L, 1):
        if i == 162:
            out.append('#if\tsparc\t/* ' + T + ': the SPARC original defines vtrip_control and vtrip_getbuf before vtrip_input */')
            out += L[287:339] + ['', '#endif\t/* ' + T + ' */']
        if i == 287:
            out += ['#if\tsparc\t/* ' + T + ': vtrip_control and vtrip_getbuf are defined before vtrip_input */', '#else\t/* ' + T + ' */']
        if i == 244:
            out += ['#if\tsparc\t/* ' + T + ': the SPARC original compares unit first */', '\tif (unit != vp->vunit) {', '#else\t/* ' + T + ' */', l,
                    '#endif\t/* ' + T + ' */']
            continue
        if i == 249 and vid != 't04':
            arm = {'t01': ['\tif (vp->vmtu)', '\t\tvmtu = vp->vmtu;', '\telse', '\t\tvmtu = vtrip_mtu;'],
                   't02': ['\tvmtu = vp->vmtu;', '\tif (vmtu == 0)', '\t\tvmtu = vtrip_mtu;'],
                   't03': ['\tif (vp->vmtu == 0)', '\t\tvmtu = vtrip_mtu;', '\telse', '\t\tvmtu = vp->vmtu;'],
                   't05': ['\tvmtu = vp->vmtu;', '\tif (!vmtu)', '\t\tvmtu = vtrip_mtu;'],
                   't06': ['\tif (!vp->vmtu)', '\t\tvmtu = vtrip_mtu;', '\telse', '\t\tvmtu = vp->vmtu;']}[vid]
            out += ['#if\tsparc\t/* ' + T + ': the SPARC original chooses vmtu with an if/else */'] + arm + ['#else\t/* ' + T + ' */', l, '#endif\t/* ' + T + ' */']
            continue
        out.append(l)
        if i == 339:
            out.append('#endif\t/* ' + T + ' */')
    return '\n'.join(out)


def funcs(lines):
    return [l[:-1] for l in lines if re.match(r'^[a-z_A-Z]+\($', l) or re.match(r'^(SRHash|SRIsEqual|vtrip_config|llc_reply|llc_send)\(', l)]


class T911(unittest.TestCase):
    def test_edit_equals_built(self):
        for v in V.VIDS:
            t, m = V.edit(MAIN, v)
            self.assertEqual(t, build(v), v)
            back, _ = V.strip_arms(t, 'sparc', V.TAG)
            self.assertEqual(back, MAIN)
            self.assertTrue(all(l.startswith(('#if\tsparc', '#else\t', '#endif\t')) for l in t.split('\n') if V.TAG in l))
            self.assertEqual(t.count(V.TAG), 11 if v != 't04' else 8)

    def test_sparc_view_order(self):
        want = ['SRHash', 'SRIsEqual', 'vtrip_output', 'vtrip_control', 'vtrip_getbuf', 'vtrip_input', 'vtrip_attach', 'vtrip_config',
                'nullsap_input', 'llc_reply', 'llc_send']
        self.assertEqual([f.split('(')[0] for f in funcs(MAIN.split('\n'))], ['SRHash', 'SRIsEqual', 'vtrip_output', 'vtrip_input', 'vtrip_attach',
                                                                             'vtrip_config', 'vtrip_control', 'vtrip_getbuf', 'nullsap_input', 'llc_reply', 'llc_send'])
        for v in V.VIDS:
            s = V.sparc_view(V.edit(MAIN, v)[0])
            self.assertEqual([f.split('(')[0] for f in funcs(s)], want, v)
            self.assertEqual(s.count('\tif (unit != vp->vunit) {'), 1)
            self.assertNotIn('\tif (vp->vunit != unit) {', s)
            self.assertEqual(s.count('\tvmtu = vp->vmtu ? vp->vmtu : vtrip_mtu;'), 1 if v == 't04' else 0)
            self.assertEqual(sum(1 for l in s if l == 'vtrip_control('), 1)

    def test_warn_line_map(self):
        got = {v: V.edit(MAIN, v)[1][V.WARN_LINE] for v in V.VIDS}
        self.assertEqual(got, {'t01': 320, 't02': 319, 't03': 320, 't04': 313, 't05': 319, 't06': 320})
        for v in V.VIDS:
            t, m = V.edit(MAIN, v)
            self.assertEqual(t.split('\n')[m[V.WARN_LINE] - 1], MAIN.split('\n')[V.WARN_LINE - 1])

    def test_expected_stderr(self):
        with open(V.CTRL_ERR, 'rb') as f:
            e = f.read()
        m = V.edit(MAIN, 't01')[1]
        x = V.expected_stderr(e, m)
        self.assertEqual(x, e.replace(b'if_vtrip.c:254:', b'if_vtrip.c:320:'))
        with self.assertRaises(AssertionError):
            V.expected_stderr(e + b'src/src/bsd/net/if_vtrip.c:300: warning: x\n', m)

    def test_anchor_rejection(self):
        with self.assertRaises(AssertionError):
            V.edit(MAIN.replace('vtrip_getbuf(\n', 'vtrip_getbufX(\n'), 't01')
        with self.assertRaises(AssertionError):
            V.edit(MAIN, 't07')
        with self.assertRaises(AssertionError):
            V.edit(V.edit(MAIN, 't01')[0], 't01')

    def test_symbol_gate(self):
        c = [('_a%d' % i, 'UNDF', None, True, 0) for i in range(66)] + [('_t', 'SECT', '__text', False, 8), ('_d', 'SECT', '__data', False, 38),
                                                                        ('_c', 'COMMON', None, True, 24), ('_k', 'SECT', '__const', True, 0),
                                                                        ('_u', 'SECT', '__text', True, 0), ('_v', 'SECT', '__text', True, 44),
                                                                        ('_w', 'SECT', '__const', False, 16)]
        self.assertEqual(len(c), 73)
        self.assertTrue(V.symbol_gate(c, list(c))['ok'])
        moved = [x if x[0] != '_t' else ('_t', 'SECT', '__text', False, 900) for x in c]
        self.assertTrue(V.symbol_gate(c, moved)['ok'])
        for bad in ([x if x[0] != '_d' else ('_d', 'SECT', '__data', False, 40) for x in c],
                    [x if x[0] != '_c' else ('_c', 'COMMON', None, True, 8) for x in c],
                    [x if x[0] != '_t' else ('_t', 'SECT', '__text', True, 8) for x in c],
                    c + [('_t', 'SECT', '__text', False, 8)], c[:-1], c + [('_x', 'UNDF', None, True, 0)]):
            self.assertFalse(V.symbol_gate(c, bad)['ok'])
        self.assertFalse(V.symbol_gate(c[:-1], c[:-1])['ok'])

    def good(self):
        fs = []
        o = 0
        for n, s in V.ORIG_FUNCS:
            fs.append(dict(names=[n], section='__TEXT,__text', range=[o, o + s], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0))
            o += s
        for n in ('_SRTablePrototype', '_IFTYPE_IP', '_IFTYPE_NULLSAP'):
            fs.append(dict(names=[n], section='__TEXT,__const', range=[0, 1], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0))
        return dict(run_ok=True, compiled=True, stderr_ok=True, symbols_ok=True, sections=[list(x) for x in V.SECTIONS],
                    l1=dict(verdict='OBJECT_MATCH', reasons=[]),
                    placements={'__TEXT,__text': hex(V.TEXT0), '__DATA,__data': '0xf010c240', '__TEXT,__const': '0xf00f4c98'},
                    text_places=list(V.TEXT_PLACES), functions=fs, global_ok=True)

    def test_judge(self):
        g = self.good()
        self.assertEqual(V.judge(**g)['status'], 'supported')
        self.assertEqual(V.TEXT_PLACES, sorted([('_SRHash', 0), ('_SRIsEqual', 44), ('_vtrip_output', 96), ('_vtrip_control', 712), ('_vtrip_getbuf', 1036),
                                                ('_vtrip_input', 1148), ('_vtrip_attach', 3044), ('_vtrip_config', 3580), ('_nullsap_input', 3616),
                                                ('_llc_reply', 4128), ('_llc_send', 4156)]))
        for k, v, st in (('global_ok', False, 'invalid'), ('run_ok', False, 'invalid'), ('compiled', False, 'compile failed'),
                         ('stderr_ok', False, 'invalid'), ('symbols_ok', False, 'invalid'),
                         ('l1', dict(verdict='OBJECT_MATCH', reasons=['x']), 'not supported'), ('l1', dict(verdict='NOT_MATCH', reasons=[]), 'not supported'),
                         ('sections', [['__TEXT', '__text', 4312], ['__DATA', '__data', 229], ['__TEXT', '__const', 55]], 'not supported'),
                         ('text_places', sorted(list(V.TEXT_PLACES)[:-1] + [('_vtrip_input', 712)]), 'not supported'),
                         ('placements', {'__TEXT,__text': hex(V.TEXT0), '__DATA,__data': '0xf010c240', '__TEXT,__const': None}, 'not supported'),
                         ('functions', g['functions'][:13], 'not supported')):
            h = dict(g)
            h[k] = v
            self.assertEqual(V.judge(**h)['status'], st, k)
        for f, val in (('refs_unverified', 1), ('bytes', 1), ('verdict', 'DIFF'), ('refs_differ', 1)):
            for i in (0, 12):
                h = self.good()
                h['functions'][i][f] = val
                self.assertEqual(V.judge(**h)['status'], 'not supported', (f, i))
        h = self.good()
        h['functions'][3], h['functions'][5] = h['functions'][5], h['functions'][3]
        self.assertEqual(V.judge(**h)['status'], 'not supported')

    def test_choose(self):
        self.assertEqual(V.choose({'t01': 'not supported', 't02': 'supported', 't04': 'supported', 't05': 'supported'}, True), ['t02', 't05', 't04'])
        self.assertEqual(V.choose({'t01': 'supported'}, False), [])
        self.assertEqual(V.choose({v: 'not supported' for v in V.VIDS}, True), [])

    def test_changes_912(self):                                   # plan 912
        import json
        R = '09_validation/reconstruction/'
        ch = [json.load(open(R + 'm5-sparc-%s-adopt-20261116.json' % k))['summary']['object_match']['changed'] for k in ('vfs', 'mloader', 'kmsg', 'kexit', 'dlabel')]
        c = V.changes_912(*ch)
        self.assertEqual(len(c), 22)
        self.assertEqual(c[-1], {'V815__L2_203__disk_label.o': ['NOT_MATCH', 'OBJECT_MATCH']})
        self.assertEqual(c[-2], ch[3])
        with self.assertRaises(AssertionError):
            V.changes_912(*(ch[:4] + [{'V815__L2_203__disk_label.o': ['NOT_MATCH', 'NOT_MATCH']}]))

    def test_provenance_ok912(self):                              # plan 912
        rows = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n')]
        mr = [r for r in rows if r[0] == V.MAIN][0]
        orow = [r for r in rows if r[0] == V.OVL_FILE]
        ms, osha = V.sha(V.MAIN), V.sha(V.OVL_FILE)
        self.assertTrue(V.provenance_ok912(orow, ms, osha, mr))
        self.assertFalse(V.provenance_ok912(orow + orow, ms, osha, mr))
        for i, f in ((2, lambda s: s.replace('D054', 'D05x')), (2, lambda s: s.replace('D229', 'D22x')), (3, lambda s: s + 'x'), (4, lambda s: s[:-1]),
                     (5, lambda s: s.replace('plan 912 (D229)', 'plan 912')), (5, lambda s: s.replace('sparc-if_vtrip.diff', 'x.diff')),
                     (6, lambda s: s.split('; ')[0]), (1, lambda s: 'nextmach')):
            bad = list(orow[0]); bad[i] = f(bad[i])
            self.assertFalse(V.provenance_ok912([bad], ms, osha, mr), i)
        self.assertFalse(V.provenance_ok912(orow, ms, '0' * 64, mr))
        self.assertFalse(V.provenance_ok912(orow, ms, osha, mr[:6]))


if __name__ == '__main__':
    unittest.main()
