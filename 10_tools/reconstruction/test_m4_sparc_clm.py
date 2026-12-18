#!/usr/bin/env python3
"""test_m4_sparc_clm.py -- plan 1025: tests of m4_sparc_clm.py (pure parts and the original facts; expectations rebuilt here, negative
cases; after test_m4_sparc_fam.py with the required own COMMON symbols and the text reference check)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_clm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ORIG = {'_printf', '_panic', '_hz', '_master_cpu', '_clk14_lim', '_a_flts', '_sys_fatal_flt'}
TEXT = {'clock': 2048, 'async_fault': 4324, 'p4m35_memerr': 624, 'clock_fault': 6372, 'fault_p4m35': 4948}
DATA = {'clock': (108, 112), 'async_fault': (5477, 5480), 'p4m35_memerr': (594, 600), 'clock_fault': (5589, 5592), 'fault_p4m35': (6074, 6080)}
LOCALS = {'clock': [0, 60], 'async_fault': [], 'p4m35_memerr': [412], 'clock_fault': [0, 60], 'fault_p4m35': [5892]}
OWN = {'clock': {'_clk14_lim': 16}, 'async_fault': {'_a_flts': 1536, '_sys_fatal_flt': 24}, 'p4m35_memerr': {},
       'clock_fault': {'_clk14_lim': 16, '_a_flts': 1536, '_sys_fatal_flt': 24}, 'fault_p4m35': {'_a_flts': 1536, '_sys_fatal_flt': 24}}
NPTR = {'clock': 0, 'async_fault': 16, 'p4m35_memerr': 0, 'clock_fault': 16, 'fault_p4m35': 16}


def words(unit):
    """a made-up original text: one image sethi at 0, one hardware sethi at 4, one call out of the unit at 8, one call inside at 12."""
    n = TEXT[unit] // 4
    w = [0x01000000] * n
    w[0] = 0x113c0466
    w[1] = 0x113fbfa8
    w[2] = 0x40000000 | n
    w[3] = 0x40000002
    return b''.join(x.to_bytes(4, 'big') for x in w)


def hi(o, t=2, **k):
    return dict(dict(scattered=False, address=o, symbolnum=0, pcrel=0, length=2, extern=1, type=t), **k)


def text_relocs(hiat=(0,), callat=(8,)):
    import sparc_reloc as R
    num = {v: k for k, v in R.TYPES.items()} if isinstance(getattr(R, 'TYPES', None), dict) else NUM
    out = []
    for o in hiat:
        out += [hi(o, num['HI22']), hi(0, num['PAIR'])]
    return out + [hi(o, num['WDISP30'], pcrel=1) for o in callat]


def _numbers():
    import sparc_reloc as R
    out = {}
    for t in range(16):
        try:
            out[R.type_name(dict(type=t, scattered=False))] = t
        except Exception:
            pass
    return out


NUM = _numbers()


def fake_syms(unit, dloc=None, com=None):
    s = X.spec(unit)
    a0 = s['funcs'][0][1]
    o = [(n, 'SECT', '__text', True, a - a0) for n, a, z in s['funcs']]
    o += [(n, 'SECT', '__data', True, p) for n, e, p in s['data']['defs']]
    o += [('_ld%d' % p, 'SECT', '__data', False, p) for p in (LOCALS[unit] if dloc is None else dloc)]
    o += [(n, 'COMMON', None, True, z) for n, z in (OWN[unit] if com is None else com).items()]
    return o + [('_printf', 'UNDF', None, True, 0), ('_panic', 'UNDF', None, True, 0), ('_master_cpu', 'COMMON', None, True, 8)]


def van(o, **k):
    return dict(dict(scattered=False, address=o, symbolnum=2, pcrel=0, length=2, extern=0, type=0), **k)


def fake_ob(unit, syms=None, text=None, talign=2, dalign=3, dsize=None, dflags=0, drel=None, trel=None, more=(), drop=()):
    s = X.spec(unit)
    S = [dict(segname='__TEXT', sectname='__text', size=TEXT[unit] if text is None else text, flags=0, align=talign,
              relocs=text_relocs() if trel is None else trel),
         dict(segname='__DATA', sectname='__data', size=DATA[unit][1] if dsize is None else dsize, flags=dflags, align=dalign,
              relocs=drel if drel is not None else [van(o) for o in s['data']['relocs']])]
    S = [x for x in S if x['sectname'] not in drop] + [dict(m) for m in more]
    for i, x in enumerate(S):
        x.update(index=i + 1, addr=0, nreloc=len(x['relocs']))
    return dict(filetype=1, cputype=14, endian='big', sections=S, symbols=[dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(unit))])


def G(unit, sy=None, t=True, img=ORIG, ob=None, **k):
    sy = sy or fake_syms(unit)
    return X.gate_ok(X.gates(ob or fake_ob(unit, syms=sy, **k), sy, unit, ORIG, img, [('__TEXT,__text', 8, 0, '__TEXT,__text', 0, t)], words(unit)))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual({u: sum(z for n, a, z in X.spec(u)['funcs']) for u in X.UNITS}, TEXT)
        self.assertEqual({u: X.spec(u)['data']['size'] for u in X.UNITS}, DATA)
        self.assertEqual({u: X.spec(u)['data']['locals'] for u in X.UNITS}, LOCALS)
        self.assertEqual({u: len(X.spec(u)['data']['relocs']) for u in X.UNITS}, NPTR)
        self.assertEqual({u: X.own_commons(u) for u in X.UNITS}, OWN)
        self.assertEqual([len(b['funcs']) for b in X.BODY.values()], [4, 19, 5])
        f = [x for b in X.BODY.values() for x in b['funcs']]
        self.assertEqual((f[0][1], f[-1][1] + f[-1][2], sum(x[2] for x in f), len(f)), (X.T0, X.T1, 6996, 28))
        self.assertTrue(all([b for u in us for b in X.UNITS[u][1]] == list(X.BODY) for us in X.FORMS.values()))
        self.assertEqual(X.want_places('fault_p4m35'), {'__TEXT,__text': '0xf00a5b08', '__DATA,__data': '0xf0119940'})
        self.assertEqual(X.BODY['P']['data']['addr'], 0xf011aea8)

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
        self.assertEqual((len(runs), len(exps)), (10, 5))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[-1]), ('sparc', '-O2', 'stage/P1025p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % u]))
            self.assertEqual(exps[j], 'EXPECT P1025p01__%s__%s.o' % (X.UNITS[u][0], u))
        for bad in ('00', '21', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)

    def test_gates_sections(self):
        for u in X.UNITS:
            self.assertTrue(G(u), u)
            self.assertFalse(G(u, t=False))
            lo, hi_ = DATA[u]
            self.assertTrue(G(u, dsize=lo))
            for k in (dict(text=TEXT[u] - 4), dict(talign=6), dict(dalign=7), dict(dsize=lo - 1), dict(dsize=hi_ + 1), dict(dflags=1), dict(drop=('__data',)),
                      dict(drel=[van(0)] + [van(o) for o in X.spec(u)['data']['relocs']]),
                      dict(more=[dict(segname='__TEXT', sectname='__const', size=4, flags=0, align=2, relocs=[])]),
                      dict(more=[dict(segname='__DATA', sectname='__bss', size=4, flags=1, align=2, relocs=[])])):
                self.assertFalse(G(u, **k), (u, k))

    def test_gates_symbols(self):
        for u in X.UNITS:
            s = fake_syms(u)
            for bad in (('_hz', 'COMMON', None, True, 8), ('_nope', 'UNDF', None, True, 0), ('_hz', 'UNDF', None, True, 4), ('_hz', 'UNDF', None, False, 0), s[0]):
                self.assertFalse(G(u, sy=s + [bad]), (u, bad))
            self.assertTrue(G(u, sy=s + [('_hz', 'UNDF', None, True, 0)]))
            self.assertFalse(G(u, sy=fake_syms(u, dloc=LOCALS[u] + [16])))
            d = [x for x in s if x[2] == '__data' and x[3]]
            if d:
                o = [x for x in s if x != d[0]]
                self.assertFalse(G(u, sy=o))
                self.assertFalse(G(u, sy=o + [(d[0][0], 'SECT', '__data', True, d[0][4] + 4)]))

    def test_own_commons(self):
        for u in X.UNITS:
            for n, z in OWN[u].items():
                less = {k: v for k, v in OWN[u].items() if k != n}
                self.assertFalse(G(u, sy=fake_syms(u, com=less)), (u, n))                                          # missing
                self.assertFalse(G(u, sy=fake_syms(u, com=dict(less, **{n: z + 8}))), (u, n))                      # wrong size
                self.assertFalse(G(u, sy=fake_syms(u, com=less) + [(n, 'UNDF', None, True, 0)]), (u, n))           # only declared
        self.assertFalse(G('p4m35_memerr', sy=fake_syms('p4m35_memerr', com={'_a_flts': 1536})))
        self.assertFalse(G('clock', sy=fake_syms('clock', com={'_clk14_lim': 16, '_a_flts': 1536})))

    def test_text_refs(self):
        for u in X.UNITS:
            for tr in (text_relocs(hiat=()), text_relocs(callat=()), text_relocs(hiat=(0, 0)), text_relocs(callat=(8, 8)), text_relocs() + [van(16)],
                       text_relocs() + [van(0)], text_relocs(hiat=(4,))):
                self.assertFalse(G(u, trel=tr), u)
            self.assertTrue(G(u, trel=text_relocs(callat=(8, 12))))
            self.assertTrue(G(u, trel=text_relocs(hiat=(0, 20))))

    def test_data_check(self):
        l1 = lambda n, **k: dict(dict(byte_differences=0, references=n, refs_differ=0, refs_unverified=0), **k)
        for u in X.UNITS:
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
                      dict(l=l1(n, byte_differences=1)), dict(l=l1(n + 1)), dict(g=o[:-8]), dict(r=R + [van(4)])):
                self.assertFalse(D(**k), (u, list(k)))

    def test_judge(self):
        for u in X.UNITS:
            s = X.spec(u)
            a0 = s['funcs'][0][1]
            F = [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + z], image_range=[a, a + z], bytes=0, refs_differ=0, refs_unverified=0,
                      verdict='MATCH', data_sections={}) for n, a, z in s['funcs']]
            sy = fake_syms(u)
            g = X.gates(fake_ob(u, syms=sy), sy, u, ORIG, ORIG, [], words(u))
            J = lambda run=True, dep=True, comp=True, g=g, l1=dict(verdict='OBJECT_MATCH', reasons=[]), pl=X.want_places(u), f=F, gl=True, d=True, err=True: \
                X.judge(u, run, dep, comp, g, l1, pl, f, gl, d, err, 0)['status']
            self.assertEqual(J(), 'supported', u)
            self.assertEqual([J(run=False), J(gl=False), J(dep=False), J(comp=False), J(g=dict(g, own_commons_ok=False)), J(g=dict(g, text_refs_ok=False))],
                             ['invalid', 'invalid', 'preprocess failed', 'compile failed', 'gate', 'gate'])
            for k in (dict(d=False), dict(err=False), dict(l1=dict(verdict='NOT_MATCH', reasons=['x'])), dict(f=F[:-1]), dict(f=[dict(F[0], bytes=4)] + F[1:]),
                      dict(f=[dict(F[0], refs_differ=1)] + F[1:]), dict(pl={'__TEXT,__text': '0xf00a530c'})):
                self.assertEqual(J(**k), 'not supported', (u, list(k)))
        st = {u: 'supported' for u in X.UNITS}
        st.update(clock_fault='gate')
        self.assertEqual(dict(X.forms_of(st)), {'F3': True, 'CE': False, 'EP': True})

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        for b in X.BODY.values():                                           # the original itself: an object without relocations must fail
            t = O.img.read(b['funcs'][0][1], sum(z for n, a, z in b['funcs']))
            u = [k for k, v in X.UNITS.items() if v[1] == [[q for q in X.BODY if X.BODY[q] is b][0]]][0]
            ok, prob = X.text_refs_check(dict(sections=[dict(segname='__TEXT', sectname='__text', relocs=[])]), u, t)
            self.assertFalse(ok)
            self.assertTrue(any(p[1] == 'sethi' for p in prob) and any(p[1] == 'call' for p in prob))


if __name__ == '__main__':
    unittest.main()
