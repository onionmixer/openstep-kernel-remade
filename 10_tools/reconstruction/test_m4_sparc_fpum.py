#!/usr/bin/env python3
"""test_m4_sparc_fpum.py -- plan 1039: tests of m4_sparc_fpum.py (pure parts and the original facts; expectations rebuilt here, negative cases;
after test_m4_sparc_acfm.py: two units without data, four switch tables, exact undefined names and LO10 places, one constant)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_fpum as X
import m3_sparc_wide as W
import sparc_reloc as R

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEXT = {'map_alloc': 348, 'fpu_unpack': 6048}
T0 = {'map_alloc': 0xf00aaf0c, 'fpu_unpack': 0xf00ad5b0}
NUMF = {'map_alloc': 2, 'fpu_unpack': 27}
STAT = {0xf00ad5b0, 0xf00ad5f8, 0xf00ad718, 0xf00ad810, 0xf00adabc, 0xf00add98, 0xf00ae27c, 0xf00ae504}
JT = [a - 0xf00ad5b0 + 4 * k for a in (0xf00ad718 + 40, 0xf00ad810 + 68, 0xf00adabc + 68, 0xf00add98 + 68) for k in range(6)]
UND = {'map_alloc': {'_kernel_map', '_kernel_object', '_page_mask', '_lock_done', '_lock_write', '_vm_map_delete', '_vm_map_find', '_vm_map_insert',
                     '_vm_map_remove', '_vm_object_reference'}, 'fpu_unpack': {'_fubyte', '_fuword', '_suword'}}
LO = {'map_alloc': [12, 40, 108, 144, 200, 220, 224, 252, 264, 280, 304, 328], 'fpu_unpack': [380, 656, 1340, 2072]}
CONST = 0xf00aed20 - 0xf00ad5b0
ORIG = UND['map_alloc'] | UND['fpu_unpack'] | {'_hz'}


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
    """a made-up original text: an image sethi at 0, a hardware sethi at 4, a call out of the unit at 8, one inside at 16; the constant; the
    table words hold an image address."""
    n = TEXT[unit] // 4
    w = [0x01000000] * n
    w[0], w[1], w[2], w[4] = 0x113c0466, 0x113fbfa8, 0x40000000 | n, 0x40000002
    if unit == 'fpu_unpack':
        w[CONST // 4] = 0x113c0000
        for o in JT:
            w[o // 4] = T0[unit] + 64
    return b''.join(x.to_bytes(4, 'big') for x in w)


def rel(o, t, **k):
    """an external relocation to symbol 27: the first undefined one of fpu_unpack (no local symbol in either unit)."""
    return dict(dict(scattered=False, address=o, symbolnum=len(STAT) + 19, pcrel=0, length=2, extern=1, type=t), **k)


def van(o, **k):
    return dict(dict(scattered=False, address=o, symbolnum=1, pcrel=0, length=2, extern=0, type=0), **k)


def text_relocs(unit, hiat=(0,), callat=(8,), lo=None, jt=None, **k):
    out = []
    for o in hiat:
        out += [rel(o, NUM['HI22']), rel(0, NUM['PAIR'])]
    for o in LO[unit] if lo is None else lo:
        out += [rel(o, NUM['LO10']), rel(0, NUM['PAIR'])]
    out += [rel(o, NUM['WDISP30'], pcrel=1) for o in callat]
    return out + [van(o, **(k if o == JT[0] else {})) for o in (JT if jt is None else jt) if unit == 'fpu_unpack']


def fake_syms(unit, und=None):
    s = X.spec(unit)
    o = [(n, 'SECT', '__text', a not in STAT, a - T0[unit]) for n, a, z in s['funcs']]
    return o + [(n, 'UNDF', None, True, 0) for n in sorted(UND[unit] if und is None else und)]


def fake_ob(unit, syms=None, text=None, talign=2, trel=None, more=(), drop=()):
    S = [dict(segname='__TEXT', sectname='__text', size=TEXT[unit] if text is None else text, flags=0, align=talign, relocs=text_relocs(unit) if trel is None else trel)]
    S = [x for x in S if x['sectname'] not in drop] + [dict(m) for m in more]
    for i, x in enumerate(S):
        x.update(index=i + 1, addr=0, nreloc=len(x['relocs']))
    return dict(filetype=1, cputype=14, endian='big', sections=S, symbols=[dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(unit))])


def G(unit, sy=None, t=True, img=ORIG, **k):
    sy = sy or fake_syms(unit)
    return X.gate_ok(X.gates(fake_ob(unit, syms=sy, **k), sy, unit, ORIG, img, [('__TEXT,__text', 8, 0, '__TEXT,__text', 0, t)], words(unit)))


SEC = lambda seg, sect, size=4, flags=0: dict(segname=seg, sectname=sect, size=size, flags=flags, align=2, relocs=[])


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual(list(X.UNITS), ['map_alloc', 'fpu_unpack'])
        for u in X.UNITS:
            s = X.spec(u)
            f = s['funcs']
            self.assertEqual((sum(z for n, a, z in f), len(f), f[0][1], f[-1][1] + f[-1][2]), (TEXT[u], NUMF[u], T0[u], T0[u] + TEXT[u]))
            self.assertEqual((s['jt'], s['data'], s['bss'], X.own_commons(u)), (JT if u == 'fpu_unpack' else [], None, None, {}))
            self.assertEqual({a for n, a, z in f if n in s['local_text']}, STAT if u == 'fpu_unpack' else set())
            self.assertEqual((set(X.UNDEFINED[u]), X.LO_SITES[u], X.OK_STATUS[u]), (UND[u], LO[u], ('supported',)))
            self.assertEqual(X.want_places(u), {'__TEXT,__text': hex(T0[u])})
        self.assertEqual((dict(X.CONST_SETHI), X.HEADER_COMMONS), ({0xf00aed20: 0xf0000000}, {}))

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
        self.assertEqual((len(runs), len(exps)), (4, 2))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[-1]), ('sparc', '-O2', 'stage/P1039p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % u]))
        for bad in ('00', '31', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)

    def test_gates_sections(self):
        for u in X.UNITS:
            self.assertTrue(G(u), u)
            self.assertFalse(G(u, t=False))
            for k in (dict(text=TEXT[u] - 4), dict(talign=8), dict(more=[SEC('__TEXT', '__const')]), dict(more=[SEC('__DATA', '__bss', flags=1)]),
                      dict(more=[SEC('__DATA', '__data', size=0)]), dict(more=[SEC('__DATA', '__data')]), dict(drop=('__text',))):
                self.assertFalse(G(u, **k), k)

    def test_gates_symbols(self):
        for u in X.UNITS:
            s = fake_syms(u)
            for bad in (('_hz', 'COMMON', None, True, 8), ('_nope', 'UNDF', None, True, 0), ('_hz', 'UNDF', None, True, 0), s[0], s[-1], ('_st', 'SECT', '__text', False, 4),
                        ('_x', 'SECT', '__data', False, 0)):
                self.assertFalse(G(u, sy=s + [bad]), bad)
            for n in UND[u]:
                self.assertFalse(G(u, sy=fake_syms(u, und=UND[u] - {n})), n)
                self.assertFalse(G(u, sy=[x if x[0] != n else (n, 'COMMON', None, True, 8) for x in s]), n)
            for i, x in enumerate(s[:NUMF[u]]):                          # a global function static, a static one global, a moved one
                self.assertFalse(G(u, sy=s[:i] + [x[:3] + (not x[3],) + x[4:]] + s[i + 1:]), x)
                self.assertFalse(G(u, sy=s[:i] + [x[:4] + (x[4] + 4,)] + s[i + 1:]), x)
        self.assertFalse(G('fpu_unpack', img=ORIG | {'_fsi_round'}))

    def test_refs(self):
        for u in X.UNITS:
            for tr in (text_relocs(u, hiat=()), text_relocs(u, callat=()), text_relocs(u, hiat=(0, 0)), text_relocs(u, callat=(8, 8)), text_relocs(u) + [van(20)],
                       text_relocs(u, lo=LO[u][1:]), text_relocs(u, lo=LO[u] + [24]), text_relocs(u, lo=[4] + LO[u][1:])):
                self.assertFalse(G(u, trel=tr), u)
            self.assertTrue(G(u, trel=text_relocs(u, callat=(8, 16))))
        self.assertFalse(G('fpu_unpack', trel=text_relocs('fpu_unpack', hiat=(0, CONST))))

    def test_tables(self):
        u = 'fpu_unpack'
        for o in JT:
            self.assertFalse(G(u, trel=text_relocs(u, jt=[x for x in JT if x != o])), o)
        for k in (dict(symbolnum=2), dict(pcrel=1), dict(length=1), dict(type=NUM['WDISP30']), dict(extern=1), dict(address=JT[0] + 2)):
            self.assertFalse(G(u, trel=text_relocs(u, **k)), k)

    def test_data_check(self):
        for u in X.UNITS:
            self.assertTrue(X.data_check(u, None, [], None, None)['ok'])
            self.assertFalse(X.data_check(u, b'', [], None, None)['ok'])
            self.assertFalse(X.data_check(u, None, [van(0)], None, None)['ok'])

    def test_judge(self):
        for u in X.UNITS:
            s = X.spec(u)
            F = [dict(names=[n], section='__TEXT,__text', range=[a - T0[u], a - T0[u] + z], image_range=[a, a + z], bytes=0, refs_differ=0, refs_unverified=0,
                      verdict='MATCH', data_sections={}) for n, a, z in s['funcs']]
            sy = fake_syms(u)
            g = X.gates(fake_ob(u, syms=sy), sy, u, ORIG, ORIG, [], words(u))
            good = dict(verdict='OBJECT_MATCH', reasons=[])
            J = lambda run=True, dep=True, comp=True, g=g, l1=good, pl=X.want_places(u), f=F, gl=True, d=True, err=True, br=0: \
                X.judge(u, run, dep, comp, g, l1, pl, f, gl, d, err, br)['status']
            self.assertEqual(J(), 'supported')
            self.assertEqual([J(run=False), J(gl=False), J(dep=False), J(comp=False), J(g=dict(g, undefined_ok=False)), J(g=dict(g, lo_sites_ok=False))],
                             ['invalid', 'invalid', 'preprocess failed', 'compile failed', 'gate', 'gate'])
            for k in [dict(d=False), dict(err=False), dict(l1=dict(verdict='NOT_MATCH', reasons=['x'])), dict(f=F[:-1]), dict(f=[dict(F[0], bytes=4)] + F[1:]),
                      dict(f=[dict(F[0], refs_differ=1)] + F[1:]), dict(f=[dict(F[0], refs_unverified=1)] + F[1:]), dict(pl={'__TEXT,__text': hex(T0[u] + 4)})]:
                self.assertEqual(J(**k), 'not supported', list(k))
        self.assertEqual(dict(X.forms_of(dict(map_alloc='supported', fpu_unpack='supported'))), {'AF2': True})
        self.assertEqual(dict(X.forms_of(dict(map_alloc='supported', fpu_unpack='not supported'))), {'AF2': False})

    def test_original(self):
        import copy, m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        t = copy.deepcopy(X.TABLES)
        t['_fsi_packint'][1][3] = 188
        und = dict(X.UNDEFINED, fpu_unpack=['_fubyte', '_fuword'])
        for name, bad in (('TABLES', t), ('UNDEFINED', und), ('CONST_SETHI', {}), ('CALLED', dict(X.CALLED, _fsi_packint=['__fp_pack'] * 2)),
                          ('LO_SITES', dict(X.LO_SITES, fpu_unpack=LO['fpu_unpack'][1:])), ('RANGES', dict(X.RANGES, A=(0xf00aaf0c, 0xf00ab034)))):
            keep = getattr(X, name)
            setattr(X, name, bad)
            try:
                self.assertFalse(X.original_ok(O), name)
            finally:
                setattr(X, name, keep)
        self.assertTrue(X.original_ok(O))


if __name__ == '__main__':
    unittest.main()
