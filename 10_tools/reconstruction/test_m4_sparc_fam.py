#!/usr/bin/env python3
"""test_m4_sparc_fam.py -- plan 1022: tests of m4_sparc_fam.py (pure parts and the original facts; expectations rebuilt here, negative
cases; after test_m4_sparc_trm.py with the __bss rule, the exact local places, the header commons and the joined units)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_fam as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMG = {'_printf', '_panic', '_vac', '_buf', '_nbuf', '_bufx', '_iom'}
ORIG = {'_printf', '_panic', '_vac', '_buf', '_nbuf', '_iom'}
TEXT = {'ipltospl': 20, 'mb_machdep': 1472, 'module': 880, 'swift': 1520, 'vik': 2548, 'iplmb': 1492, 'mbmodule': 2352, 'modswift': 2400, 'swiftvik': 4068}
DATA = {'ipltospl': None, 'mb_machdep': (196, 200), 'module': (704, 704), 'swift': (362, 368), 'vik': (1026, 1032), 'iplmb': (196, 200),
        'mbmodule': (904, 904), 'modswift': (1066, 1072), 'swiftvik': (1394, 1400)}
LOCALS = {'mb_machdep': [0], 'module': [], 'swift': [8], 'vik': [24, 28], 'iplmb': [0], 'mbmodule': [0], 'modswift': [712], 'swiftvik': [8, 392, 396]}
NJT = {'ipltospl': 0, 'mb_machdep': 0, 'module': 29, 'swift': 29, 'vik': 29, 'iplmb': 0, 'mbmodule': 29, 'modswift': 58, 'swiftvik': 58}
BSS = [0, 160, 180, 184, 188]
WITH_BSS = ('mb_machdep', 'iplmb', 'mbmodule')
DUNITS = [u for u in X.UNITS if u != 'ipltospl']


def fake_syms(unit, dloc=None, bloc=None):
    s = X.spec(unit)
    a0 = s['funcs'][0][1]
    o = [(n, 'SECT', '__text', n not in s['local_text'], a - a0) for n, a, z in s['funcs']]
    if s['data']:
        o += [(n, 'SECT', '__data', True, p) for n, e, p in s['data']['defs']]
        o += [('_ld%d' % p, 'SECT', '__data', False, p) for p in (LOCALS[unit] if dloc is None else dloc)]
    if unit in WITH_BSS:
        o += [('_lb%d' % p, 'SECT', '__bss', False, p) for p in (BSS if bloc is None else bloc)]
    return o + [('_printf', 'UNDF', None, True, 0), ('_panic', 'UNDF', None, True, 0), ('_nbuf', 'COMMON', None, True, 8)]


def van(o, sym=2, **k):
    return dict(dict(scattered=False, address=o, symbolnum=sym, pcrel=0, length=2, extern=0, type=0), **k)


def fake_ob(unit, syms=None, text=None, talign=2, dalign=3, dsize=None, bsize=192, bflags=1, dflags=0, drel=None, jrel=None, more=(), drop=()):
    s = X.spec(unit)
    tr = [dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=5)] + (jrel if jrel is not None else [van(o, 1) for o in s['jt']])
    S = [dict(segname='__TEXT', sectname='__text', size=TEXT[unit] if text is None else text, flags=0, align=talign, relocs=tr)]
    if s['data']:
        S.append(dict(segname='__DATA', sectname='__data', size=DATA[unit][1] if dsize is None else dsize, flags=dflags, align=dalign,
                      relocs=drel if drel is not None else [van(o) for o in s['data']['relocs']]))
    if unit in WITH_BSS:
        S.append(dict(segname='__DATA', sectname='__bss', size=bsize, flags=bflags, align=2, relocs=[]))
    S = [x for x in S if x['sectname'] not in drop] + [dict(m) for m in more]
    for i, x in enumerate(S):
        x.update(index=i + 1, addr=0, nreloc=len(x['relocs']))
    return dict(filetype=1, cputype=14, endian='big', sections=S, symbols=[dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(unit))])


def G(unit, sy=None, t=True, img=IMG, orig=ORIG, ob=None, **k):
    sy = sy or fake_syms(unit)
    return X.gate_ok(X.gates(ob or fake_ob(unit, syms=sy, **k), sy, unit, orig, img, [('__TEXT,__text', 8, 0, '__TEXT,__text', 0, t)]))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual({u: sum(z for n, a, z in X.spec(u)['funcs']) for u in X.UNITS}, TEXT)
        self.assertEqual({u: X.spec(u)['data'] and X.spec(u)['data']['size'] for u in X.UNITS}, DATA)
        self.assertEqual({u: X.spec(u)['data']['locals'] for u in DUNITS}, LOCALS)
        self.assertEqual({u: len(X.spec(u)['jt']) for u in X.UNITS}, NJT)
        self.assertEqual([u for u in X.UNITS if X.spec(u)['bss']], list(WITH_BSS))
        self.assertEqual([len(b['funcs']) for b in X.BODY.values()], [1, 7, 6, 6, 9])
        f = [x for b in X.BODY.values() for x in b['funcs']]
        self.assertTrue(all(f[k][1] + f[k][2] == f[k + 1][1] for k in range(len(f) - 1)))
        self.assertEqual((f[0][1], f[-1][1] + f[-1][2], sum(x[2] for x in f)), (X.T0, X.T1, 6440))
        self.assertEqual([a for n, a, z in f if n in X.UNNAMED], [0xf009a388, 0xf009a4d4, 0xf009a5bc])
        self.assertTrue(all([b for u in us for b in X.UNITS[u][1]] == list(X.BODY) for us in X.FORMS.values()))
        self.assertEqual((X.want_places('iplmb'), X.want_places('ipltospl')),
                         ({'__TEXT,__text': '0xf009a0b0', '__DATA,__data': '0xf01171d8', '__DATA,__bss': '0xf013149c'}, {'__TEXT,__text': '0xf009a0b0'}))

    def test_compose(self):
        h = '/* h */\n' + X.MARK
        self.assertEqual(X.compose(h, ['a\n', 'b\n']), h + 'a\nb\n')
        for bad in (('/* h */\n', ['a\n']), (h + 'x\n', ['a\n']), (h, ['a\n' + X.MARK]), (h, ['a\r\n']), ('/*\r*/\n' + X.MARK, ['a\n'])):
            with self.assertRaises(AssertionError):
                X.compose(*bad)

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual((len(runs), len(exps)), (18, 9))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[-1]), ('sparc', '-O2', 'stage/P1022p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % u]))
            self.assertEqual(exps[j], 'EXPECT P1022p01__%s__%s.o' % (X.UNITS[u][0], u))
        for bad in ('00', '21', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)

    def test_gates_sections(self):
        for u in X.UNITS:
            self.assertTrue(G(u), u)
            self.assertFalse(G(u, t=False))
            self.assertFalse(G(u, text=TEXT[u] - 4))
            self.assertFalse(G(u, talign=6))
            self.assertFalse(G(u, more=[dict(segname='__TEXT', sectname='__const', size=4, flags=0, align=2, relocs=[])]))
        for u in DUNITS:
            lo, hi = DATA[u]
            self.assertTrue(G(u, dsize=lo))
            for k in (dict(dsize=lo - 1), dict(dsize=hi + 1), dict(dflags=1), dict(dalign=6), dict(drop=('__data',)), dict(drel=[van(0)] + [van(o) for o in X.spec(u)['data']['relocs']])):
                self.assertFalse(G(u, **k), (u, k))
        for u in WITH_BSS:
            for k in (dict(bsize=188), dict(bflags=0), dict(drop=('__bss',))):
                self.assertFalse(G(u, **k), (u, k))
        self.assertFalse(G('swift', more=[dict(segname='__DATA', sectname='__bss', size=4, flags=1, align=2, relocs=[])]))
        self.assertFalse(G('ipltospl', more=[dict(segname='__DATA', sectname='__data', size=4, flags=0, align=2, relocs=[])]))

    def test_gates_places(self):
        for u in DUNITS:
            for bad in ([p + 4 for p in LOCALS[u]] or [12], LOCALS[u] + [16]):
                self.assertFalse(G(u, sy=fake_syms(u, dloc=bad)), (u, bad))
            d = [x for x in fake_syms(u) if x[2] == '__data' and x[3]]
            if d:
                o = [x for x in fake_syms(u) if x != d[0]]
                self.assertFalse(G(u, sy=o))
                self.assertFalse(G(u, sy=o + [(d[0][0], 'SECT', '__data', True, d[0][4] + 4)]))
                self.assertFalse(G(u, sy=o + [(d[0][0], 'SECT', '__data', False, d[0][4])]))
        for u in WITH_BSS:
            for bad in (BSS[:-1], BSS + [164], [0, 160, 180, 188, 190], [4] + BSS[1:]):
                self.assertFalse(G(u, sy=fake_syms(u, bloc=bad)), (u, bad))
            s = fake_syms(u)
            self.assertFalse(G(u, sy=[(x[0], x[1], x[2], True, x[4]) if x[0] == '_lb184' else x for x in s]))
            self.assertFalse(G(u, sy=[(x[0], x[1], x[2], True, x[4]) if x[0] == '_mbq_run' else x for x in s]))
            self.assertFalse(G(u, img=IMG | {'_lb184'}))

    def test_gates_symbols(self):
        for u in X.UNITS:
            s = fake_syms(u)
            for bad in (('_iom', 'COMMON', None, True, 4), ('_bufx', 'COMMON', None, True, 4), ('_nope', 'UNDF', None, True, 0), ('_vac', 'UNDF', None, True, 4),
                        ('_vac', 'UNDF', None, False, 0), s[0]):
                self.assertFalse(G(u, sy=s + [bad]), (u, bad))
            self.assertTrue(G(u, sy=s + [('_buf', 'COMMON', None, True, 8), ('_vac', 'UNDF', None, True, 0)]))
            if any(y[1] == 'SECT' and not y[3] for y in s):
                ob = fake_ob(u)
                i = [k for k, y in enumerate(ob['symbols']) if y['kind'] == 'SECT' and not y['ext']][0]
                ob['sections'][0]['relocs'].append(dict(scattered=False, address=12, symbolnum=i, pcrel=1, length=2, extern=1, type=5))
                self.assertFalse(G(u, ob=ob))

    def test_jump_tables(self):
        for u in [u for u in X.UNITS if NJT[u]]:
            jt = X.spec(u)['jt']
            J = lambda rs: X.jt_check(fake_ob(u, jrel=rs), u)[0]
            ok = [van(o, 1) for o in jt]
            self.assertTrue(J(ok))
            self.assertTrue(J(ok + [van(4, 1)]))
            self.assertTrue(J([van(jt[0], 1, scattered=True, value=100)] + ok[1:]))
            self.assertFalse(J([van(jt[0], 1, scattered=True, value=TEXT[u] + 4)] + ok[1:]))
            for rs in (ok[1:], ok + [ok[3]], [van(jt[0], 2)] + ok[1:], [van(jt[0], 1, pcrel=1)] + ok[1:], [van(jt[0], 1, length=1)] + ok[1:],
                       [van(jt[0], 1, extern=1)] + ok[1:], ok + [van(jt[2], 1, type=5, pcrel=1)], ok + [van(jt[2] + 2, 1)]):
                self.assertFalse(J(rs), u)
                self.assertFalse(G(u, jrel=rs), u)

    def test_data_check(self):
        l1 = lambda n, **k: dict(dict(byte_differences=0, references=n, refs_differ=0, refs_unverified=0), **k)
        for u in DUNITS:
            s = X.spec(u)['data']
            o = bytearray(s['orig'])
            for k in s['strings']:
                o[k:k + 2] = b'ab'
            for k in s['relocs']:
                o[k:k + 4] = b'\xf0\x09\xa6\x84'
            db = bytearray(o)
            for k in s['relocs']:
                db[k:k + 4] = b'\0\0\0\x10'
            R, o, db, n = [van(k) for k in s['relocs']], bytes(o), bytes(db), len(s['relocs'])
            D = lambda b=db, r=R, g=o, l=l1(n): X.data_check(u, b, r, g, l)['ok']
            self.assertTrue(D(), u)
            self.assertTrue(D(b=db[:DATA[u][0]]))
            b2 = bytearray(db)
            b2[s['strings'][1]] ^= 1
            for k in (dict(b=bytes(b2)), dict(b=db[:DATA[u][0] - 1]), dict(b=db + bytes(8)), dict(b=None), dict(l=None), dict(l=l1(n, refs_differ=1)),
                      dict(l=l1(n, byte_differences=1)), dict(l=l1(n + 1)), dict(g=o[:-8]), dict(r=R + [van(4 if 4 not in s['relocs'] else 184)])):
                self.assertFalse(D(**k), (u, list(k)))
        self.assertTrue(X.data_check('ipltospl', None, [], None, None)['ok'])
        self.assertFalse(X.data_check('ipltospl', b'\0' * 8, [], None, None)['ok'])

    def _f(self, u):
        s = X.spec(u)
        a0, us = s['funcs'][0][1], s['bss']['users'] if s['bss'] else []
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + z], image_range=[a, a + z], bytes=0, refs_differ=0, refs_unverified=0,
                     verdict='MATCH_UNVERIFIED' if n in us else 'MATCH', data_sections={'__DATA,__bss': 'unverified'} if n in us else {}) for n, a, z in s['funcs']]

    def test_judge(self):
        for u in X.UNITS:
            sy = fake_syms(u)
            g = X.gates(fake_ob(u, syms=sy), sy, u, ORIG, IMG, [])
            b, F = u in WITH_BSS, self._f(u)
            ok = dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified']) if b else dict(verdict='OBJECT_MATCH', reasons=[])
            J = lambda run=True, dep=True, comp=True, g=g, l1=ok, pl=X.want_places(u), f=F, gl=True, d=True, err=True, nb=20: \
                X.judge(u, run, dep, comp, g, l1, pl, f, gl, d, err, nb)['status']
            self.assertEqual(J(), 'text and data supported, bss unverified' if b else 'supported', u)
            self.assertEqual([J(run=False), J(gl=False), J(dep=False), J(comp=False), J(g=dict(g, sections_ok=False)), J(g=dict(g, jump_tables_ok=False))],
                             ['invalid', 'invalid', 'preprocess failed', 'compile failed', 'gate', 'gate'])
            for k in (dict(d=False), dict(err=False), dict(l1=dict(verdict='NOT_MATCH', reasons=['x'])), dict(f=F[:-1]), dict(f=[dict(F[0], bytes=4)] + F[1:]),
                      dict(f=[dict(F[0], refs_differ=1)] + F[1:]), dict(pl={'__TEXT,__text': '0xf009a0b4'})):
                self.assertEqual(J(**k), 'not supported', (u, list(k)))
            if b:
                self.assertEqual(J(nb=2), 'not supported')
                self.assertEqual(J(f=[dict(x, verdict='MATCH', data_sections={}) if x['names'] == ['_mbq_run'] else x for x in F]), 'not supported')
        st = {u: 'supported' for u in X.UNITS}
        st.update(mb_machdep=X.OK_STATUS[1], iplmb='gate', mbmodule='gate', swiftvik='not supported')
        self.assertEqual(dict(X.forms_of(st)), {'F5': True, 'IM': False, 'MO': False, 'OS': True, 'SV': False})

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        self.assertEqual(O.img.read(X.D0, len(X.SCCS) + 1), X.SCCS + b'\0')
        for u in ('module', 'swift', 'vik'):                               # every table word of the original points into its own function
            s = X.spec(u)
            a0 = s['funcs'][0][1]
            n, fa, fz = [x for x in s['funcs'] if x[0].endswith('_print_sfsr')][0]
            self.assertTrue(all(fa <= int.from_bytes(O.img.read(a0 + o, 4), 'big') < fa + fz for o in s['jt']), u)


if __name__ == '__main__':
    unittest.main()
