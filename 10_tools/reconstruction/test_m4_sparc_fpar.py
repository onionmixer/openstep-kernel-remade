#!/usr/bin/env python3
"""test_m4_sparc_fpar.py -- plan 1040: tests of m4_sparc_fpar.py (pure parts and the original facts; expectations rebuilt here, negative cases;
after test_m4_sparc_fpum.py: two forms of one text that overlap, ten switch tables, one SCCS text without relocation)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_fpar as X
import m3_sparc_wide as W
import sparc_reloc as R

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEXT = {'fpu_arith': 9544, 'fpu_sim': 15592}
T0 = {'fpu_arith': 0xf00ab068, 'fpu_sim': 0xf00ab068}
NUMF = {'fpu_arith': 14, 'fpu_sim': 41}
ST1 = {0xf00ab068, 0xf00ab218, 0xf00ac318, 0xf00acb40, 0xf00acd30}
STAT = ST1 | {0xf00ad5b0, 0xf00ad5f8, 0xf00ad718, 0xf00ad810, 0xf00adabc, 0xf00add98, 0xf00ae27c, 0xf00ae504}
NST = {'fpu_arith': 5, 'fpu_sim': 13}
JT1 = [a - 0xf00ab068 + o + 4 * k for a, o, c in ((0xf00ab768, 240, 6), (0xf00abd04, 112, 6), (0xf00ac318, 108, 53), (0xf00acb40, 64, 16), (0xf00acd30, 236, 8),
                                                  (0xf00ad034, 172, 6)) for k in range(c)]
JT = {'fpu_arith': JT1, 'fpu_sim': JT1 + [a - 0xf00ab068 + 4 * k for a in (0xf00ad718 + 40, 0xf00ad810 + 68, 0xf00adabc + 68, 0xf00add98 + 68) for k in range(6)]}
UND = {'fpu_arith': {'__fp_pack', '__fp_pack_word', '__fp_read_pfreg', '__fp_read_vfreg', '__fp_read_word', '__fp_unpack', '__fp_unpack_word', '__fp_write_pfreg',
                     '__fp_write_vfreg', '__fp_write_word', '_fpu_add3wc', '_fpu_cmpli', '_fpu_error_nan', '_fpu_neg2wc', '_fpu_normalize', '_fpu_rightshift',
                     '_fpu_set_exception', '_fpu_sub3wc', '_read_iureg'}, 'fpu_sim': {'__fp_read_pfreg', '__fp_write_pfreg', '_fubyte', '_fuword', '_suword'}}
LO1 = [0xf00ab768 + 220, 0xf00abd04 + 92, 0xf00ac318 + 88, 0xf00ac968 + 16, 0xf00ac968 + 28, 0xf00ac9a4 + 36, 0xf00ac9a4 + 48, 0xf00acb40 + 44, 0xf00acd30 + 216,
       0xf00ad034 + 152]
LO = {'fpu_arith': [a - 0xf00ab068 for a in LO1], 'fpu_sim': [a - 0xf00ab068 for a in LO1 + [0xf00ad5b0 + o for o in (380, 656, 1340, 2072)]]}
CONST = 0xf00aed20 - 0xf00ab068
TXT = b'@(#)div.c 1.11 92/07/21 SMI\0'
ORIG = UND['fpu_arith'] | UND['fpu_sim'] | {'_hz'}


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
    if unit == 'fpu_sim':
        w[CONST // 4] = 0x113c0000
    for o in JT[unit]:
        w[o // 4] = T0[unit] + 64
    return b''.join(x.to_bytes(4, 'big') for x in w)


def rel(o, t, **k):
    """an external relocation to symbol 41: an undefined one in fpu_sim, beyond the symbols of fpu_arith (no local symbol in either unit)."""
    return dict(dict(scattered=False, address=o, symbolnum=41, pcrel=0, length=2, extern=1, type=t), **k)


def van(o, **k):
    return dict(dict(scattered=False, address=o, symbolnum=1, pcrel=0, length=2, extern=0, type=0), **k)


def text_relocs(unit, hiat=(0,), callat=(8,), lo=None, jt=None, **k):
    out = []
    for o in hiat:
        out += [rel(o, NUM['HI22']), rel(0, NUM['PAIR'])]
    for o in LO[unit] if lo is None else lo:
        out += [rel(o, NUM['LO10']), rel(0, NUM['PAIR'])]
    out += [rel(o, NUM['WDISP30'], pcrel=1) for o in callat]
    return out + [van(o, **(k if o == JT[unit][0] else {})) for o in (JT[unit] if jt is None else jt)]


def fake_syms(unit, und=None):
    s = X.spec(unit)
    o = [(n, 'SECT', '__text', a not in STAT, a - T0[unit]) for n, a, z in s['funcs']]
    return o + [(n, 'UNDF', None, True, 0) for n in sorted(UND[unit] if und is None else und)] + [('_sccsid', 'SECT', '__data', False, 0)]


def fake_ob(unit, syms=None, text=None, talign=2, trel=None, more=(), drop=(), dsize=28, drel=()):
    S = [dict(segname='__TEXT', sectname='__text', size=TEXT[unit] if text is None else text, flags=0, align=talign, relocs=text_relocs(unit) if trel is None else trel),
         dict(segname='__DATA', sectname='__data', size=dsize, flags=0, align=3, relocs=list(drel))]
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
        self.assertEqual(list(X.UNITS), ['fpu_arith', 'fpu_sim'])
        for u in X.UNITS:
            s = X.spec(u)
            f = s['funcs']
            self.assertEqual((sum(z for n, a, z in f), len(f), f[0][1], f[-1][1] + f[-1][2]), (TEXT[u], NUMF[u], T0[u], T0[u] + TEXT[u]))
            self.assertEqual((s['jt'], s['data'], s['bss'], X.own_commons(u)), (JT[u], dict(addr=0xf011c138, orig=32, size=(28, 32), defs=[], locals=[0], relocs=[], strings=[0], ends=[]), None, {}))
            self.assertEqual({a for n, a, z in f if n in s['local_text']}, ST1 if u == 'fpu_arith' else STAT)
            self.assertEqual((set(X.UNDEFINED[u]), X.LO_SITES[u], X.OK_STATUS[u]), (UND[u], LO[u], ('supported',)))
            self.assertEqual(X.want_places(u), {'__TEXT,__text': hex(T0[u]), '__DATA,__data': '0xf011c138'})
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
            self.assertEqual((c[3], c[35], c[-1]), ('sparc', '-O2', 'stage/P1040p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % u]))
        for bad in ('00', '31', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)

    def test_gates_sections(self):
        for u in X.UNITS:
            self.assertTrue(G(u), u)
            self.assertFalse(G(u, t=False))
            for k in (dict(text=TEXT[u] - 4), dict(talign=8), dict(more=[SEC('__TEXT', '__const')]), dict(more=[SEC('__DATA', '__bss', flags=1)]),
                      dict(more=[SEC('__DATA', '__data')]), dict(drop=('__text',)), dict(drop=('__data',)), dict(dsize=27), dict(dsize=33),
                      dict(drel=[van(0)])):
                self.assertFalse(G(u, **k), k)
            self.assertTrue(G(u, dsize=32))

    def test_gates_symbols(self):
        for u in X.UNITS:
            s = fake_syms(u)
            for bad in (('_hz', 'COMMON', None, True, 8), ('_nope', 'UNDF', None, True, 0), ('_hz', 'UNDF', None, True, 0), s[0], s[-1], s[-2], ('_st', 'SECT', '__text', False, 4),
                        ('_x', 'SECT', '__data', False, 4), ('_x', 'SECT', '__data', True, 0)):
                self.assertFalse(G(u, sy=s + [bad]), bad)
            for n in UND[u]:
                self.assertFalse(G(u, sy=fake_syms(u, und=UND[u] - {n})), n)
                self.assertFalse(G(u, sy=[x if x[0] != n else (n, 'COMMON', None, True, 8) for x in s]), n)
            for i, x in enumerate(s[:NUMF[u]]):                          # a global function static, a static one global, a moved one
                self.assertFalse(G(u, sy=s[:i] + [x[:3] + (not x[3],) + x[4:]] + s[i + 1:]), x)
                self.assertFalse(G(u, sy=s[:i] + [x[:4] + (x[4] + 4,)] + s[i + 1:]), x)
            self.assertFalse(G(u, sy=s[:-1]))
            self.assertFalse(G(u, img=ORIG | {'_fsi_fpop'}))
        self.assertFalse(G('fpu_sim', img=ORIG | {'_fsi_round'}))

    def test_refs(self):
        for u in X.UNITS:
            for tr in (text_relocs(u, hiat=()), text_relocs(u, callat=()), text_relocs(u, hiat=(0, 0)), text_relocs(u, callat=(8, 8)), text_relocs(u) + [van(20)],
                       text_relocs(u, lo=LO[u][1:]), text_relocs(u, lo=LO[u] + [24]), text_relocs(u, lo=[4] + LO[u][1:])):
                self.assertFalse(G(u, trel=tr), u)
            self.assertTrue(G(u, trel=text_relocs(u, callat=(8, 16))))
        self.assertFalse(G('fpu_sim', trel=text_relocs('fpu_sim', hiat=(0, CONST))))

    def test_tables(self):
        for u in X.UNITS:
            for o in JT[u][::7] + JT[u][-1:]:
                self.assertFalse(G(u, trel=text_relocs(u, jt=[x for x in JT[u] if x != o])), o)
            for k in (dict(symbolnum=2), dict(pcrel=1), dict(length=1), dict(type=NUM['WDISP30']), dict(extern=1), dict(address=JT[u][0] + 2)):
                self.assertFalse(G(u, trel=text_relocs(u, **k)), k)

    def test_data_check(self):
        good = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=0)
        for u in X.UNITS:
            D = lambda b=TXT, r=(), o=TXT + bytes(4), l=good: X.data_check(u, b, list(r), o, l)['ok']
            self.assertTrue(D() and D(b=TXT + bytes(4)))
            for k in (dict(b=None), dict(b=TXT[:-1]), dict(b=TXT.replace(b'11', b'12')), dict(b=TXT + bytes(8)), dict(o=TXT + b'\0\0\0x'), dict(o=TXT), dict(l=None),
                      dict(l=dict(good, byte_differences=1)), dict(l=dict(good, references=1)), dict(r=[van(0)])):
                self.assertFalse(D(**k), k)

    def test_parts(self):
        self.assertEqual((X.PARTS, X.PINNED_B2[0]), (['H', 'B1', 'B2'], 'scratch/p1039/iter/p02/parts/G.body'))
        for nn in ('01', '02'):
            self.assertTrue(X.b2_ok(nn) and X.cand_texts_ok(nn))
            rd = lambda b: open(X.part(nn, b), encoding='latin1', newline='').read()
            self.assertEqual((X.unit_text(nn, 'fpu_arith'), X.unit_text(nn, 'fpu_sim')), (rd('H') + rd('B1'), rd('H') + rd('B1') + rd('B2')))
        keep = X.part
        X.part = lambda nn, b: keep(nn, 'B1' if b == 'B2' else b)
        try:
            self.assertFalse(X.b2_ok('02'))
        finally:
            X.part = keep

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
                      dict(f=[dict(F[0], refs_differ=1)] + F[1:]), dict(f=[dict(F[0], refs_unverified=1)] + F[1:]), dict(pl={'__TEXT,__text': hex(T0[u])}),
                      dict(pl={'__TEXT,__text': hex(T0[u] + 4), '__DATA,__data': '0xf011c138'})]:
                self.assertEqual(J(**k), 'not supported', list(k))
        self.assertEqual(dict(X.forms_of(dict(fpu_arith='supported', fpu_sim='supported'))), {'F1': True, 'F': True})
        self.assertEqual(dict(X.forms_of(dict(fpu_arith='supported', fpu_sim='compile failed'))), {'F1': True, 'F': False})

    def test_original(self):
        import copy, m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        t = copy.deepcopy(X.TABLES)
        t['_fsi_fpop'][1][27] = 1412
        und = dict(X.UNDEFINED, fpu_sim=['_fubyte', '_fuword', '_suword'])
        for name, bad in (('TABLES', t), ('UNDEFINED', und), ('CONST_SETHI', {}), ('CALLED', dict(X.CALLED, _fsi_fpop=['_fpu_simulator'])),
                          ('LO_SITES', dict(X.LO_SITES, fpu_arith=LO['fpu_arith'][1:])), ('RANGES', dict(X.RANGES, B1=(0xf00ab068, 0xf00ad034))),
                          ('SCCS', (X.SCCS[0], X.SCCS[1].replace(b'1.11', b'1.12')))):
            keep = getattr(X, name)
            setattr(X, name, bad)
            try:
                self.assertFalse(X.original_ok(O), name)
            finally:
                setattr(X, name, keep)
        self.assertTrue(X.original_ok(O))


if __name__ == '__main__':
    unittest.main()
