#!/usr/bin/env python3
"""test_m4_sparc_promm.py -- plan 1034: tests of m4_sparc_promm.py (pure parts and the original facts; expectations rebuilt here, negative
cases; after test_m4_sparc_pmap.py: switch tables, a __bss with five local objects, one-character strings, the pass mark per unit)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_promm as X
import m3_sparc_wide as W
import sparc_reloc as R

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ORIG = {'_panic', '_strcmp', '_romp', '_hz'}
TEXT = {'prom': 6180, 'atou': 152, 'prom_atou': 6332}
WITH = ('prom', 'prom_atou')                            # the units with data, bss and tables
LOC = [0, 4, 36, 292, 296]
BSSU = ['_prom_getidprom', '_prom_rootnode', '_prom_stdinpath', '_prom_stdoutpath']
T0 = 0xf00aed50
TAB = [a - T0 + 4 * k for a, n in ((0xf00af81c, 84), (0xf00b0040, 5), (0xf00b00f4, 5), (0xf00b0194, 5)) for k in range(n)]
BSS = 'text and data supported, bss unverified'


def _numbers():
    out = {}
    for t in range(16):
        try:
            out[R.type_name(dict(type=t, scattered=False))] = t
        except Exception:
            pass
    return out


NUM = _numbers()


def words(unit):
    """a made-up original text: an image sethi at 0, a hardware sethi at 4, a call out of the unit at 8, one inside at 12; the table words
    look like an image sethi and must be skipped."""
    n = TEXT[unit] // 4
    w = [0x01000000] * n
    w[0], w[1], w[2], w[3] = 0x113c0466, 0x113fbfa8, 0x40000000 | n, 0x40000002
    for o in TAB if unit in WITH else []:
        w[o // 4] = 0x113c0466
    return b''.join(x.to_bytes(4, 'big') for x in w)


def rel(o, t, **k):
    return dict(dict(scattered=False, address=o, symbolnum=0, pcrel=0, length=2, extern=1, type=t), **k)


def van(o, **k):
    return dict(dict(scattered=False, address=o, symbolnum=1, pcrel=0, length=2, extern=0, type=0), **k)


def text_relocs(unit, hiat=(0,), callat=(8,), tab=None):
    out = []
    for o in hiat:
        out += [rel(o, NUM['HI22']), rel(0, NUM['PAIR'])]
    return out + [rel(o, NUM['WDISP30'], pcrel=1) for o in callat] + ([van(o) for o in TAB] if tab is None and unit in WITH else tab or [])


def fake_syms(unit, bloc=LOC):
    s = X.spec(unit)
    a0 = s['funcs'][0][1]
    o = [(n, 'SECT', '__text', n != X.UNNAMED, a - a0) for n, a, z in s['funcs']]
    if unit in WITH:
        o += [('_obp_romvec_version', 'SECT', '__data', True, 288)] + [('_lb%d' % p, 'SECT', '__bss', False, p) for p in bloc]
    return o + [('_romp', 'UNDF', None, True, 0), ('_panic', 'UNDF', None, True, 0)]


def fake_ob(unit, syms=None, text=None, talign=2, dalign=3, dsize=628, dflags=0, drel=(), trel=None, bsize=552, balign=2, bflags=1, more=(), drop=()):
    S = [dict(segname='__TEXT', sectname='__text', size=TEXT[unit] if text is None else text, flags=0, align=talign,
              relocs=text_relocs(unit) if trel is None else trel)]
    if unit in WITH:
        S.append(dict(segname='__DATA', sectname='__data', size=dsize, flags=dflags, align=dalign, relocs=list(drel)))
        S.append(dict(segname='__DATA', sectname='__bss', size=bsize, flags=bflags, align=balign, relocs=[]))
    S = [x for x in S if x['sectname'] not in drop] + [dict(m) for m in more]
    for i, x in enumerate(S):
        x.update(index=i + 1, addr=0, nreloc=len(x['relocs']))
    return dict(filetype=1, cputype=14, endian='big', sections=S,
                symbols=[dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(unit))])


def G(unit, sy=None, t=True, img=ORIG, **k):
    sy = sy or fake_syms(unit)
    return X.gate_ok(X.gates(fake_ob(unit, syms=sy, **k), sy, unit, ORIG, img, [('__TEXT,__text', 8, 0, '__TEXT,__text', 0, t)], words(unit)))


SEC = lambda seg, sect, size=4, flags=0: dict(segname=seg, sectname=sect, size=size, flags=flags, align=2, relocs=[])


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual({u: sum(z for n, a, z in X.spec(u)['funcs']) for u in X.UNITS}, TEXT)
        self.assertEqual({u: X.spec(u)['jt'] for u in X.UNITS}, {u: TAB if u in WITH else [] for u in TEXT})
        self.assertEqual({u: X.spec(u)['local_text'] for u in X.UNITS}, {u: [X.UNNAMED] if u in WITH else [] for u in TEXT})
        for u in WITH:
            s = X.spec(u)
            d, b = s['data'], s['bss']
            self.assertEqual((d['addr'], d['orig'], d['size'], d['locals'], d['relocs'], len(d['strings']), d['defs']),
                             (0xf011c158, 632, (628, 632), [], [], 31, [('_obp_romvec_version', True, 288)]))
            self.assertEqual((b['addr'], b['size'], b['locals'], b['users']), (0xf0131564, 552, LOC, BSSU))
        self.assertEqual((X.spec('atou')['data'], X.spec('atou')['bss']), (None, None))
        f = [x for b in X.BODY.values() for x in b['funcs']]
        self.assertEqual((f[0][1], f[-1][1] + f[-1][2], sum(x[2] for x in f), len(f)), (T0, 0xf00b060c, 6332, 66))
        self.assertTrue(all([b for u in us for b in X.UNITS[u][1]] == list(X.BODY) for us in X.FORMS.values()))
        self.assertEqual(X.want_places('prom_atou'), {'__TEXT,__text': '0xf00aed50', '__DATA,__data': '0xf011c158', '__DATA,__bss': '0xf0131564'})
        self.assertEqual(X.want_places('atou'), {'__TEXT,__text': '0xf00b0574'})
        self.assertEqual((X.HEADER_COMMONS, X.CONST_SETHI, X.OWN_TEXT, X.own_commons('prom_atou')), ({}, {}, {}, {}))

    def test_compose(self):
        h = '/* h */\n' + X.MARK
        self.assertEqual(X.compose(h, ['a\n', 'b\n']), h + 'a\nb\n')
        for bad in (('/* h */\n', ['a\n']), (h + 'x\n', ['a\n']), (h, ['a\n' + X.MARK]), (h, ['a\r\n'])):
            with self.assertRaises(AssertionError):
                X.compose(*bad)

    def test_lines(self):
        with open(W.G1X_CMD) as f:
            g = f.read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual((len(runs), len(exps)), (6, 3))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[-1]), ('sparc', '-O2', 'stage/P1034p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % u]))
        for bad in ('00', '31', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)

    def test_gates_sections(self):
        for u in X.UNITS:
            self.assertTrue(G(u), u)
            self.assertFalse(G(u, t=False))
            for k in (dict(text=TEXT[u] - 4), dict(talign=8), dict(more=[SEC('__TEXT', '__const')])):
                self.assertFalse(G(u, **k), (u, k))
        for u in WITH:
            self.assertTrue(G(u, dsize=632))
            for k in (dict(dsize=627), dict(dsize=633), dict(dflags=1), dict(drop=('__data',)), dict(drop=('__bss',)), dict(drel=[van(36)]), dict(dalign=4),
                      dict(bsize=548), dict(bsize=560), dict(balign=3), dict(bflags=0)):
                self.assertFalse(G(u, **k), (u, k))
        for m in (SEC('__DATA', '__data'), SEC('__DATA', '__bss', flags=1)):
            self.assertFalse(G('atou', more=[m]))

    def test_gates_symbols(self):
        for u in X.UNITS:
            s = fake_syms(u)
            for bad in (('_hz', 'COMMON', None, True, 8), ('_nope', 'UNDF', None, True, 0), ('_hz', 'UNDF', None, True, 4), ('_hz', 'UNDF', None, False, 0),
                        s[0], ('_lbss', 'SECT', '__bss', False, 8), ('_st', 'SECT', '__text', False, 4)):
                self.assertFalse(G(u, sy=s + [bad]), (u, bad))
            self.assertTrue(G(u, sy=s + [('_hz', 'UNDF', None, True, 0)]))
            self.assertFalse(G(u, sy=[x if x != s[0] else x[:3] + (False,) + x[4:] for x in s]), u)                # a static function
        for u in WITH:
            s = fake_syms(u)
            for k in range(len(LOC)):
                self.assertFalse(G(u, sy=fake_syms(u, bloc=LOC[:k] + LOC[k + 1:])), (u, k))
            self.assertFalse(G(u, sy=fake_syms(u, bloc=[0, 32, 36, 292, 296])))                                    # the two objects of getidprom the other way
            self.assertFalse(G(u, sy=[x if x[2] != '__bss' or x[4] else x[:3] + (True,) + x[4:] for x in s]))      # an external one
            self.assertFalse(G(u, sy=[x if x[0] != X.UNNAMED else x[:3] + (True,) + x[4:] for x in s]))            # the unnamed function external
            self.assertFalse(G(u, sy=[x if x[2] != '__data' else x[:4] + (0,) for x in s]))                        # the named datum elsewhere
            self.assertFalse(G(u, img=ORIG | {X.UNNAMED}))

    def test_tables_and_refs(self):
        for u in X.UNITS:
            for tr in (text_relocs(u, hiat=()), text_relocs(u, callat=()), text_relocs(u, hiat=(0, 0)), text_relocs(u, callat=(8, 8)), text_relocs(u) + [van(16)],
                       text_relocs(u, hiat=(4,))):
                self.assertFalse(G(u, trel=tr), u)
            self.assertTrue(G(u, trel=text_relocs(u, callat=(8, 12))))
        for u in WITH:
            T = [van(o) for o in TAB]
            for tab in (T[1:], T[:-1], T + [van(TAB[0])], T[1:] + [van(TAB[0], symbolnum=2)], T[1:] + [van(TAB[0], pcrel=1)], T[1:] + [van(TAB[0], length=1)],
                        T[1:] + [van(TAB[0], extern=1)], T + [rel(TAB[3], NUM['HI22']), rel(0, NUM['PAIR'])], T[1:] + [van(TAB[0] - 4)]):
                self.assertFalse(G(u, trel=text_relocs(u, tab=tab)), u)

    def test_string_starts(self):
        d = b'\0\0\0\0' + b'\x07\0\0\0' + b'a\0\0\0' + b'cd\0\0' + b'\xff\xff\xff\xff' + b'x'
        self.assertEqual(X.string_starts(d, []), [8, 12])
        self.assertEqual(X.string_starts(d, [8]), [12])

    def test_data_check(self):
        l1 = lambda **k: dict(dict(byte_differences=0, references=0, refs_differ=0, refs_unverified=0), **k)
        import m5_sparc_probe as P
        o = P.OrigImg('sparc').img.read(0xf011c158, 632)                     # the original bytes themselves
        for u in WITH:
            D = lambda b=o[:628], r=(), g=o, l=l1(): X.data_check(u, b, list(r), g, l)['ok']
            self.assertTrue(D(), u)
            self.assertTrue(D(b=o))
            bad = lambda k: o[:k] + bytes([o[k] ^ 1]) + o[k + 1:628]
            for k in [dict(b=bad(j)) for j in (0, 288, 291, 520, 530, 627)] + [dict(b=o[:627]), dict(b=o + bytes(8)), dict(b=None), dict(l=None), dict(l=l1(refs_differ=1)),
                      dict(l=l1(byte_differences=1)), dict(l=l1(references=1)), dict(g=o[:-8]), dict(r=[van(4)])]:
                self.assertFalse(D(**k), (u, list(k)))
        self.assertTrue(X.data_check('atou', None, [], None, None)['ok'])
        self.assertFalse(X.data_check('atou', b'', [], None, None)['ok'])

    def test_judge(self):
        for u in X.UNITS:
            s = X.spec(u)
            a0 = s['funcs'][0][1]
            F = [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + z], image_range=[a, a + z], bytes=0, refs_differ=0, refs_unverified=0,
                      verdict='MATCH' if n not in BSSU else 'MATCH_UNVERIFIED', data_sections={'__DATA,__bss': 'unverified'} if n in BSSU else {}) for n, a, z in s['funcs']]
            sy = fake_syms(u)
            g = X.gates(fake_ob(u, syms=sy), sy, u, ORIG, ORIG, [], words(u))
            good = dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified']) if u in WITH else dict(verdict='OBJECT_MATCH', reasons=[])
            J = lambda run=True, dep=True, comp=True, g=g, l1=good, pl=X.want_places(u), f=F, gl=True, d=True, err=True, br=8: \
                X.judge(u, run, dep, comp, g, l1, pl, f, gl, d, err, br)['status']
            self.assertEqual(J(), BSS if u in WITH else 'supported', u)
            self.assertEqual([J(run=False), J(gl=False), J(dep=False), J(comp=False), J(g=dict(g, text_refs_ok=False))],
                             ['invalid', 'invalid', 'preprocess failed', 'compile failed', 'gate'])
            more = [dict(br=3), dict(f=[f if f['names'] != ['_prom_rootnode'] else dict(f, verdict='MATCH', data_sections={}) for f in F]),
                    dict(f=[dict(F[0], verdict='MATCH_UNVERIFIED', data_sections={'__DATA,__bss': 'unverified'})] + F[1:]),
                    dict(l1=dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified', 'x']))] if u in WITH else \
                   [dict(l1=dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified']))]
            for k in more + [dict(d=False), dict(err=False), dict(l1=dict(verdict='NOT_MATCH', reasons=['x'])), dict(f=F[:-1]), dict(f=[dict(F[0], bytes=4)] + F[1:]),
                             dict(f=[dict(F[0], refs_differ=1)] + F[1:]), dict(f=[dict(F[0], refs_unverified=1)] + F[1:]), dict(pl={'__TEXT,__text': '0xf00aed54'})]:
                self.assertEqual(J(**k), 'not supported', (u, list(k)))
        st = dict(prom=BSS, atou='supported', prom_atou=BSS)
        self.assertEqual(dict(X.forms_of(st)), {'F2': True, 'J': True})
        self.assertEqual(dict(X.forms_of(dict(st, atou=BSS))), {'F2': False, 'J': True})
        self.assertEqual(dict(X.forms_of(dict(st, prom='not supported'))), {'F2': False, 'J': True})

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        for name, bad in (('JT', X.JT[:-1]), ('JT', [('_prom_printf', 160, 84)] + X.JT[1:]), ('BSS_USERS', dict(X.BSS_USERS, _prom_rootnode=[288])), ('B1', X.B1 + 4),
                          ('UNNAMED', '_prom_parentnode')):
            keep = getattr(X, name)
            setattr(X, name, bad)
            try:
                self.assertFalse(X.original_ok(O), name)
            finally:
                setattr(X, name, keep)
        self.assertTrue(X.original_ok(O))


if __name__ == '__main__':
    unittest.main()
