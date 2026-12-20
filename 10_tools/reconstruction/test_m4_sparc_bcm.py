#!/usr/bin/env python3
"""test_m4_sparc_bcm.py -- plan 1043: tests of m4_sparc_bcm.py (pure parts and the original facts; expectations rebuilt here, negative cases;
after test_m4_sparc_fpar.py: five units, two forms, two switch tables, a font with a reference before its start, two pointer words)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_bcm as X
import m3_sparc_wide as W
import sparc_reloc as R

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEXT = {'BasicConsoleJ': 524, 'ConMisc': 200, 'BasicConsole': 324, 'FBConsole': 4300, 'ev': 472}
T0 = {'BasicConsoleJ': 0xf00bdce4, 'ConMisc': 0xf00bdce4, 'BasicConsole': 0xf00bddac, 'FBConsole': 0xf00bdef0, 'ev': 0xf00befbc}
NUMF = {'BasicConsoleJ': 12, 'ConMisc': 7, 'BasicConsole': 5, 'FBConsole': 23, 'ev': 4}
GLOB = {'BasicConsoleJ': {0xf00bdcf0, 0xf00bde90}, 'ConMisc': {0xf00bdcf0}, 'BasicConsole': {0xf00bde90}, 'FBConsole': {0xf00bef18}, 'ev': {0xf00befbc, 0xf00beff8, 0xf00bf0e4}}
DIR = {u: 'src/machdep/sparc/' if u == 'ev' else 'src/bsd/dev/sparc/' for u in TEXT}
JT = {u: [] for u in TEXT}
JT['FBConsole'] = [0xf00be15c - 0xf00bdef0 + o + 4 * k for o, c in ((300, 45), (924, 10)) for k in range(c)]
UB = {'_IOFree', '_IOMalloc', '_prom_putchar', '_spl7', '_splx'}
UND = {'BasicConsoleJ': UB, 'ConMisc': set(), 'BasicConsole': UB,
       'FBConsole': {'.div', '_IOFree', '_IOLog', '_IOMalloc', '_panic', '_sparcfbs', '_strlen'}
       | {'_sparcfb' + x for x in ('ClearDisplay', 'DrawRect', 'FillRect', 'InvertRect', 'MoveRect', 'RestoreMode', 'RestoreRect', 'SaveRect')},
       'ev': {'_IOGetKernPort', '_convert_port_to_map', '_kernel_map', '_kernel_pmap', '_kmem_alloc_wired', '_kmem_free', '_page_mask', '_page_shift', '_page_size',
              '_pmap_extract', '_pmap_remove', '_port_release', '_printf', '_vm_map_deallocate', '_vm_map_find', '_vm_map_remove', '_vm_object_special'}}
LOB = [0xf00bde90 - 0xf00bddac + o for o in (24, 36, 60, 72)]
LO = {'BasicConsoleJ': [200 + o for o in LOB], 'ConMisc': [], 'BasicConsole': LOB,
      'FBConsole': [a - 0xf00bdef0 for a in (0xf00be0f0, 0xf00be274, 0xf00be4e4, 0xf00be6b8, 0xf00bec3c, 0xf00bed28, 0xf00bed64, 0xf00bef48, 0xf00bef54, 0xf00bef60,
                                             0xf00bef6c, 0xf00bef78, 0xf00bef84, 0xf00bef90)],
      'ev': [8, 28, 44, 144, 164, 192, 272, 320, 352, 372, 388, 424, 440]}
DATA = {'BasicConsoleJ': None, 'ConMisc': None, 'BasicConsole': None,
        'FBConsole': dict(addr=0xf0120550, orig=1272, size=(1269, 1272), defs=[('_ohlfs12', True, 0)], locals=[], relocs=[], strings=[1152, 1192, 1232], ends=[1152]),
        'ev': dict(addr=0xf0120a48, orig=160, size=(160, 160), defs=[], locals=[0], relocs=[0, 4], strings=[16, 40, 64, 112], ends=[])}
DSIZE = {'FBConsole': 1269, 'ev': 160}
COM = {'ev': {'_master_cpu': 8}}
TXT = {'FBConsole': b'\x7f' * 1152 + b'a' * 39 + b'\0' + b'b' * 39 + b'\0' + b'c' * 36 + b'\0',
       'ev': b'\0\0\0\x28\0\0\0\x10' + bytes(8) + (b'd' * 23 + b'\0') * 2 + b'e' * 47 + b'\0' + b'f' * 47 + b'\0'}
ORIG = UB | UND['FBConsole'] | UND['ev'] | {'_hz', '_master_cpu'}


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
    """a made-up original text: an image sethi at 0, a hardware sethi at 4, a call out of the unit at 12, one inside at 20; the table words hold an image
    address."""
    n = TEXT[unit] // 4
    w = [0x01000000] * n
    w[0], w[1], w[3], w[5] = 0x113c0466, 0x113fbfa8, 0x40000000 | n, 0x40000002
    for o in JT[unit]:
        w[o // 4] = T0[unit] + 64
    return b''.join(x.to_bytes(4, 'big') for x in w)


def rel(o, t, **k):
    """an external relocation to symbol 41: beyond the symbols of every unit."""
    return dict(dict(scattered=False, address=o, symbolnum=41, pcrel=0, length=2, extern=1, type=t), **k)


def van(o, **k):
    return dict(dict(scattered=False, address=o, symbolnum=1, pcrel=0, length=2, extern=0, type=0), **k)


def text_relocs(unit, hiat=(0,), callat=(12,), lo=None, jt=None, **k):
    out = []
    for o in hiat:
        out += [rel(o, NUM['HI22']), rel(0, NUM['PAIR'])]
    for o in LO[unit] if lo is None else lo:
        out += [rel(o, NUM['LO10']), rel(0, NUM['PAIR'])]
    out += [rel(o, NUM['WDISP30'], pcrel=1) for o in callat]
    return out + [van(o, **(k if o == JT[unit][0] else {})) for o in (JT[unit] if jt is None else jt)]


def fake_syms(unit, und=None, com=None):
    s = X.spec(unit)
    o = [(n, 'SECT', '__text', a in GLOB[unit], a - T0[unit]) for n, a, z in s['funcs']]
    o += [(n, 'COMMON', None, True, z) for n, z in (COM.get(unit, {}) if com is None else com).items()]
    d = {'FBConsole': [('_ohlfs12', 'SECT', '__data', True, 0)], 'ev': [('_defaultEventSrc', 'SECT', '__data', False, 0)]}.get(unit, [])
    return o + [(n, 'UNDF', None, True, 0) for n in sorted(UND[unit] if und is None else und)] + d


def dvan(o, **k):
    return dict(dict(scattered=False, address=o, symbolnum=2, pcrel=0, length=2, extern=0, type=0), **k)


def data_relocs(unit):
    return [dvan(0), dvan(4)] if unit == 'ev' else []


def fake_ob(unit, syms=None, text=None, talign=2, trel=None, more=(), drop=(), dsize=None, drel=None):
    S = [dict(segname='__TEXT', sectname='__text', size=TEXT[unit] if text is None else text, flags=0, align=talign, relocs=text_relocs(unit) if trel is None else trel)]
    if DATA[unit] is not None:
        S += [dict(segname='__DATA', sectname='__data', size=DSIZE[unit] if dsize is None else dsize, flags=0, align=3, relocs=data_relocs(unit) if drel is None else list(drel))]
    S = [x for x in S if x['sectname'] not in drop] + [dict(m) for m in more]
    for i, x in enumerate(S):
        x.update(index=i + 1, addr=0, nreloc=len(x['relocs']))
    return dict(filetype=1, cputype=14, endian='big', sections=S, symbols=[dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(unit))])


FONT_T = [('__TEXT,__text', 508, 'HI22', '__DATA,__data', -384, False), ('__TEXT,__text', 512, 'LO10', '__DATA,__data', -384, False)]


def G(unit, sy=None, t=True, img=ORIG, tg=None, **k):
    sy = sy or fake_syms(unit)
    tg = (FONT_T if unit == 'FBConsole' else []) if tg is None else tg
    return X.gate_ok(X.gates(fake_ob(unit, syms=sy, **k), sy, unit, ORIG, img, tg + [('__TEXT,__text', 8, 0, '__TEXT,__text', 0, t)], words(unit)))


SEC = lambda seg, sect, size=4, flags=0: dict(segname=seg, sectname=sect, size=size, flags=flags, align=2, relocs=[])


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual(list(X.UNITS), list(TEXT))
        for u in X.UNITS:
            s = X.spec(u)
            f = s['funcs']
            self.assertEqual((sum(z for n, a, z in f), len(f), f[0][1], f[-1][1] + f[-1][2]), (TEXT[u], NUMF[u], T0[u], T0[u] + TEXT[u]))
            self.assertEqual((s['jt'], s['data'], s['bss'], X.own_commons(u)), (JT[u], DATA[u], None, {}))
            self.assertEqual({a for n, a, z in f if n not in s['local_text']}, GLOB[u])
            self.assertEqual((set(X.UNDEFINED[u]), X.LO_SITES[u], X.OK_STATUS[u], X.rel(u)), (UND[u], LO[u], ('supported',), DIR[u] + u + '.c'))
            self.assertEqual(X.want_places(u), dict({'__TEXT,__text': hex(T0[u])}, **({'__DATA,__data': hex(DATA[u]['addr'])} if DATA[u] else {})))
        self.assertEqual((dict(X.CONST_SETHI), X.HEADER_COMMONS, X.FONT_SITES, X.PTRS), ({}, COM, {508: 'HI22', 512: 'LO10'}, {'ev': {0: 40, 4: 16}}))

    def test_own_text(self):
        self.assertEqual(X.own_text('/* h */\nint a;\n'), '/* h */\nint a;\n')
        for bad in ('int a;\n', '/* h */\nint a;', '/* h */\r\n'):
            with self.assertRaises(AssertionError):
                X.own_text(bad)

    def test_lines(self):
        with open(W.G1X_CMD) as f:
            g = f.read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual((len(runs), len(exps)), (10, 5))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[-1]), ('sparc', '-O2', 'stage/P1043p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/' + DIR[u] + u + '.c']))
        for bad in ('00', '31', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)

    def test_gates_sections(self):
        for u in X.UNITS:
            self.assertTrue(G(u), u)
            self.assertFalse(G(u, t=False))
            for k in (dict(text=TEXT[u] - 4), dict(talign=8), dict(more=[SEC('__TEXT', '__const')]), dict(more=[SEC('__DATA', '__bss', flags=1)]),
                      dict(more=[SEC('__DATA', '__data')]), dict(drop=('__text',))):
                self.assertFalse(G(u, **k), k)
        for u, lo, hi in (('FBConsole', 1268, 1273), ('ev', 156, 164)):
            for k in (dict(drop=('__data',)), dict(dsize=lo), dict(dsize=hi), dict(drel=data_relocs(u) + [dvan(8)])):
                self.assertFalse(G(u, **k), k)
        self.assertTrue(G('FBConsole', dsize=1272))

    def test_pointer_words(self):
        R_ = data_relocs('ev')
        for bad in ([], R_[:1], [R_[0], dvan(4, symbolnum=1)], [R_[0], dvan(4, extern=1)], [R_[0], dvan(4, pcrel=1)], [R_[0], dvan(4, length=1)], [R_[0], dvan(4, type=1)],
                    [R_[0], dvan(8)], [R_[0], dict(scattered=True, address=4, value=16, pcrel=0, length=2, type=0)]):
            self.assertFalse(G('ev', drel=bad), bad)
        ob = dict(sections=[dict(segname='__DATA', sectname='__data', offset=4, addr=100)])
        f = lambda a, b: b'zzzz' + a.to_bytes(4, 'big') + b.to_bytes(4, 'big')
        self.assertEqual([X.pointer_fields_ok(ob, f(a, b), 'ev') for a, b in ((140, 116), (116, 140), (140, 117), (40, 16))], [True, False, False, False])
        self.assertTrue(X.pointer_fields_ok(dict(sections=[]), b'', 'ConMisc'))

    def test_font(self):
        self.assertFalse(G('FBConsole', tg=[]))
        for i in (0, 1):
            self.assertFalse(G('FBConsole', tg=[FONT_T[i]]))
            for j, v in ((0, '__DATA,__data'), (1, 516), (2, 'LO10' if i == 0 else 'HI22'), (3, '__TEXT,__text'), (4, -380)):
                t = list(FONT_T[i])
                t[j] = v
                self.assertFalse(G('FBConsole', tg=[FONT_T[1 - i], tuple(t)]), (i, j))
        self.assertFalse(G('FBConsole', tg=FONT_T + [('__TEXT,__text', 600, 'LO10', '__DATA,__data', -4, False)]))
        for u in X.UNITS:
            if u != 'FBConsole':
                self.assertFalse(G(u, tg=FONT_T), u)

    def test_gates_symbols(self):
        for u in X.UNITS:
            s = fake_syms(u)
            for bad in (('_hz', 'COMMON', None, True, 8), ('_master_cpu', 'COMMON', None, True, 8), ('_master_cpu', 'UNDF', None, True, 0), ('_nope', 'UNDF', None, True, 0),
                        ('_hz', 'UNDF', None, True, 0), s[0], s[-1], s[-2], ('_st', 'SECT', '__text', False, 4),
                        ('_x', 'SECT', '__data', False, 4), ('_x', 'SECT', '__data', True, 0)):
                self.assertFalse(G(u, sy=s + [bad]), bad)
            for n in UND[u]:
                self.assertFalse(G(u, sy=fake_syms(u, und=UND[u] - {n})), n)
                self.assertFalse(G(u, sy=[x if x[0] != n else (n, 'COMMON', None, True, 8) for x in s]), n)
            for i, x in enumerate(s[:NUMF[u]]):                          # a global function static, a static one global, a moved one
                self.assertFalse(G(u, sy=s[:i] + [x[:3] + (not x[3],) + x[4:]] + s[i + 1:]), x)
                self.assertFalse(G(u, sy=s[:i] + [x[:4] + (x[4] + 4,)] + s[i + 1:]), x)
            self.assertFalse(G(u, sy=s[:-1]))
            self.assertFalse(G(u, img=ORIG | {X.spec(u)['local_text'][0]}))
        for com in ({}, {'_master_cpu': 4}, {'_hz': 8}, {'_master_cpu': 8, '_hz': 8}):
            self.assertFalse(G('ev', sy=fake_syms('ev', com=com)), com)

    def test_refs(self):
        for u in X.UNITS:
            for tr in (text_relocs(u, hiat=()), text_relocs(u, callat=()), text_relocs(u, hiat=(0, 0)), text_relocs(u, callat=(12, 12)), text_relocs(u) + [van(24)],
                       text_relocs(u, lo=LO[u] + [32]), text_relocs(u, lo=[4] + LO[u][1:])) + ((text_relocs(u, lo=LO[u][1:]),) if LO[u] else ()):
                self.assertFalse(G(u, trel=tr), u)
            self.assertTrue(G(u, trel=text_relocs(u, callat=(12, 20))))

    def test_tables(self):
        for u in ('FBConsole',):
            for o in JT[u][::7] + JT[u][-1:]:
                self.assertFalse(G(u, trel=text_relocs(u, jt=[x for x in JT[u] if x != o])), o)
            for k in (dict(symbolnum=2), dict(pcrel=1), dict(length=1), dict(type=NUM['WDISP30']), dict(extern=1), dict(address=JT[u][0] + 2)):
                self.assertFalse(G(u, trel=text_relocs(u, **k)), k)

    def test_data_check(self):
        for u, nr in (('FBConsole', 0), ('ev', 2)):
            good, T = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=nr), TXT[u]
            O_ = T + bytes(DATA[u]['orig'] - len(T))
            self.assertEqual(len(T), DSIZE[u])
            D = lambda b=T, r=data_relocs(u), o=O_, l=good: X.data_check(u, b, list(r), o, l)['ok']
            self.assertTrue(D() and D(b=O_))
            k0 = DATA[u]['strings'][0]
            for k in (dict(b=None), dict(b=T[:-1]), dict(b=T[:k0] + b'!' + T[k0 + 1:]), dict(b=O_ + bytes(4)), dict(o=O_[:-4]), dict(o=O_[:k0] + b'\0' + O_[k0 + 1:]), dict(l=None),
                      dict(l=dict(good, byte_differences=1)), dict(l=dict(good, refs_differ=1)), dict(l=dict(good, refs_unverified=1)), dict(l=dict(good, references=nr + 1)),
                      dict(r=data_relocs(u) + [dvan(8)]), dict(r=[dvan(2)] + data_relocs(u)[1:])):
                self.assertFalse(D(**k), k)
        self.assertFalse(X.data_check('FBConsole', TXT['FBConsole'], [], TXT['FBConsole'] + b'\0\0x', dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=0))['ok'])
        for u in ('BasicConsoleJ', 'ConMisc', 'BasicConsole'):
            self.assertEqual([X.data_check(u, b, r, None, None)['ok'] for b, r in ((None, []), (b'x', []), (None, [dvan(0)]))], [True, False, False])

    def test_parts(self):
        self.assertEqual(X.PARTS, ['H', 'S', 'B', 'F', 'E'])
        for nn in ('01', '02'):
            self.assertTrue(X.cand_texts_ok(nn))
            rd = lambda b: open(X.part(nn, b), encoding='latin1', newline='').read()
            for u, ps in (('BasicConsoleJ', 'HSB'), ('ConMisc', 'HS'), ('BasicConsole', 'HB'), ('FBConsole', 'F'), ('ev', 'E')):
                self.assertEqual(X.unit_text(nn, u), ''.join(rd(b) for b in ps))
        keep = X.part
        X.part = lambda nn, b: keep(nn, 'B' if b == 'S' else b)
        try:
            self.assertFalse(X.cand_texts_ok('02'))
        finally:
            X.part = keep

    def test_judge(self):
        for u in X.UNITS:
            s = X.spec(u)
            F = [dict(names=[n], section='__TEXT,__text', range=[a - T0[u], a - T0[u] + z], image_range=[a, a + z], bytes=0, refs_differ=0, refs_unverified=0,
                      verdict='MATCH', data_sections={}) for n, a, z in s['funcs']]
            sy = fake_syms(u)
            g = X.gates(fake_ob(u, syms=sy), sy, u, ORIG, ORIG, FONT_T if u == 'FBConsole' else [], words(u))
            good = dict(verdict='OBJECT_MATCH', reasons=[])
            J = lambda run=True, dep=True, comp=True, g=g, l1=good, pl=X.want_places(u), f=F, gl=True, d=True, err=True, br=0, u=u: \
                X.judge(u, run, dep, comp, g, l1, pl, f, gl, d, err, br)['status']
            self.assertEqual(J(), 'supported')
            self.assertEqual([J(run=False), J(gl=False), J(dep=False), J(comp=False), J(g=dict(g, undefined_ok=False)), J(g=dict(g, lo_sites_ok=False)), J(g=dict(g, pointer_fields_ok=False))],
                             ['invalid', 'invalid', 'preprocess failed', 'compile failed', 'gate', 'gate', 'gate'])
            for k in [dict(d=False), dict(err=False), dict(l1=dict(verdict='NOT_MATCH', reasons=['x'])), dict(f=F[:-1]), dict(f=[dict(F[0], bytes=4)] + F[1:]),
                      dict(f=[dict(F[0], refs_differ=1)] + F[1:]), dict(f=[dict(F[0], refs_unverified=1)] + F[1:]), dict(pl={}),
                      dict(pl=dict(X.want_places(u), **{'__TEXT,__text': hex(T0[u] + 4)})), dict(pl=dict(X.want_places(u), **{'__DATA,__data': '0xf0120000'}))]:
                self.assertEqual(J(**k), 'not supported', list(k))
        S_ = {u: 'supported' for u in X.UNITS}
        F_ = lambda **k: tuple(X.forms_of(dict(S_, **k)).values())
        self.assertEqual((list(X.FORMS), F_(), F_(BasicConsoleJ='gate'), F_(ConMisc='gate'), F_(BasicConsole='gate'), F_(FBConsole='gate'), F_(ev=X.BSS_STATUS)),
                         (['J', 'K'], (True, True), (False, True), (True, False), (True, False), (False, False), (False, False)))

    def test_original(self):
        import copy, m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        t = copy.deepcopy(X.TABLES)
        t[1][2][9] = 968
        b = copy.deepcopy(X.BODY)
        b['F']['data']['strings'] = [1152, 1192]
        for name, bad in (('TABLES', t), ('BODY', b), ('UNDEFINED', dict(X.UNDEFINED, ev=X.UNDEFINED['ev'][1:])), ('EEPROM', {}), ('PTRS', {'ev': {0: 16, 4: 40}}),
                          ('CALLED', dict(X.CALLED, _Erase=[])), ('LO_SITES', dict(X.LO_SITES, FBConsole=LO['FBConsole'][1:])), ('FONT', (0xf0120550, 1152, 380)),
                          ('RANGES', dict(X.RANGES, S=(0xf00bdce4, 0xf00bdda0))), ('HEADER_COMMONS', {'ev': {'_page_size': 8}})):
            keep = getattr(X, name)
            setattr(X, name, bad)
            try:
                self.assertFalse(X.original_ok(O), name)
            finally:
                setattr(X, name, keep)
        self.assertTrue(X.original_ok(O))


if __name__ == '__main__':
    unittest.main()
