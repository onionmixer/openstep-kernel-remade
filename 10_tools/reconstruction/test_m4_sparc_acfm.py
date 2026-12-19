#!/usr/bin/env python3
"""test_m4_sparc_acfm.py -- plan 1036: tests of m4_sparc_acfm.py (pure parts and the original facts; expectations rebuilt here, negative cases;
after test_m4_sparc_promm.py: one unit without __bss and tables, seven data relocations, two local variables, nine COMMON symbols)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_acfm as X
import m3_sparc_wide as W
import sparc_reloc as R

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ORIG = {'_panic', '_strcmp', '_romp', '_hz'}
TEXT = {'autoconf': 4708}
COM = dict(_top_devinfo=8, _dkn=8, _dk_ivec=256, _dk_read=128, _dk_bps=128, _dk_seek=128, _dk_time=128, _dk_wds=128, _dk_xfer=128)
ORIG |= set(COM)
DEFS = [('_dev_opslist', 0), ('_svimap', 4), ('_SPLMB', 68), ('_splvm_val', 72), ('_obio_ops', 280), ('_iommu_ops', 344), ('_sbus_ops', 408), ('_ukbuf', 584),
        ('_devdesc_found', 984)]
LOC = [140, 168]
PTR = {140: 80, 284: '_obio_identify', 288: '_obio_attach', 348: '_iommu_identify', 352: '_iommu_attach', 412: '_sbus_identify', 416: '_sbus_attach'}
STAT = {0xf00b07e4, 0xf00b09e4, 0xf00b0a2c, 0xf00b0a70, 0xf00b0aa8, 0xf00b0b04}
T0 = 0xf00b060c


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
    """a made-up original text: an image sethi at 0, a hardware sethi at 4, a call out of the unit at 8, one inside at 12; the two words of
    the constants are the sethi of 0xf0fffc00 and 0xf0000000."""
    n = TEXT[unit] // 4
    w = [0x01000000] * n
    w[0], w[1], w[2], w[3] = 0x113c0466, 0x113fbfa8, 0x40000000 | n, 0x40000002
    w[(0xf00b103c - T0) // 4], w[(0xf00b105c - T0) // 4] = 0x113c3fff, 0x113c0000
    return b''.join(x.to_bytes(4, 'big') for x in w)


def rel(o, t, **k):
    return dict(dict(scattered=False, address=o, symbolnum=0, pcrel=0, length=2, extern=1, type=t), **k)


def van(o, **k):
    return dict(dict(scattered=False, address=o, symbolnum=1, pcrel=0, length=2, extern=0, type=0), **k)


def text_relocs(unit, hiat=(0,), callat=(8,)):
    out = []
    for o in hiat:
        out += [rel(o, NUM['HI22']), rel(0, NUM['PAIR'])]
    return out + [rel(o, NUM['WDISP30'], pcrel=1) for o in callat]


def drel(drop=(), **k):
    return [dict(van(o, symbolnum=2 if isinstance(t, int) else 1), **(k if o == 284 else {})) for o, t in PTR.items() if o not in drop]


def fake_syms(unit, loc=LOC, com=COM):
    s = X.spec(unit)
    o = [(n, 'SECT', '__text', a not in STAT, a - T0) for n, a, z in s['funcs']]
    o += [(n, 'SECT', '__data', True, v) for n, v in DEFS] + [('_v%d' % p, 'SECT', '__data', False, p) for p in loc]
    return o + [(n, 'COMMON', None, True, z) for n, z in com.items()] + [('_romp', 'UNDF', None, True, 0), ('_panic', 'UNDF', None, True, 0)]


def fake_ob(unit, syms=None, text=None, talign=2, dalign=3, dsize=988, dflags=0, dr=None, trel=None, more=(), drop=()):
    S = [dict(segname='__TEXT', sectname='__text', size=TEXT[unit] if text is None else text, flags=0, align=talign, relocs=text_relocs(unit) if trel is None else trel),
         dict(segname='__DATA', sectname='__data', size=dsize, flags=dflags, align=dalign, relocs=drel() if dr is None else dr)]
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
        self.assertEqual(list(X.UNITS), ['autoconf'])
        s = X.spec('autoconf')
        f = s['funcs']
        self.assertEqual((sum(z for n, a, z in f), len(f), f[0][1], f[-1][1] + f[-1][2], s['jt'], s['bss']), (4708, 42, T0, 0xf00b1870, [], None))
        self.assertEqual({a for n, a, z in f if n in s['local_text']}, STAT)
        d = s['data']
        self.assertEqual((d['addr'], d['orig'], d['size'], d['locals'], d['relocs'], len(d['strings'])), (0xf011c3d0, 988, (988, 988), LOC, sorted(PTR), 44))
        self.assertEqual([(x[0], x[-1]) for x in d['defs']], sorted(DEFS))
        self.assertEqual(X.want_places('autoconf'), {'__TEXT,__text': '0xf00b060c', '__DATA,__data': '0xf011c3d0'})
        self.assertEqual((X.own_commons('autoconf'), X.HEADER_COMMONS, X.OWN_TEXT), (COM, {}, {}))
        self.assertEqual(dict(X.CONST_SETHI), {0xf00b103c: 0xf0fffc00, 0xf00b105c: 0xf0000000})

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
        self.assertEqual((len(runs), len(exps)), (2, 1))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[-1]), ('sparc', '-O2', 'stage/P1036p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % u]))
        for bad in ('00', '31', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)

    def test_gates_sections(self):
        u = 'autoconf'
        self.assertTrue(G(u))
        self.assertFalse(G(u, t=False))
        for k in (dict(text=4704), dict(talign=8), dict(more=[SEC('__TEXT', '__const')]), dict(more=[SEC('__DATA', '__bss', flags=1)]), dict(dsize=984), dict(dsize=992),
                  dict(dflags=1), dict(dalign=5), dict(drop=('__data',)), dict(drop=('__text',))):
            self.assertFalse(G(u, **k), k)

    def test_gates_symbols(self):
        u = 'autoconf'
        s = fake_syms(u)
        for bad in (('_hz', 'COMMON', None, True, 8), ('_nope', 'UNDF', None, True, 0), ('_hz', 'UNDF', None, True, 4), ('_hz', 'UNDF', None, False, 0), s[0],
                    ('_st', 'SECT', '__text', False, 4), ('_x', 'SECT', '__data', False, 176)):
            self.assertFalse(G(u, sy=s + [bad]), bad)
        self.assertTrue(G(u, sy=s + [('_hz', 'UNDF', None, True, 0)]))
        self.assertFalse(G(u, sy=[x if x != s[0] else x[:3] + (False,) + x[4:] for x in s]))                          # a static function
        for a in STAT:
            self.assertFalse(G(u, sy=[x if x[2] != '__text' or x[4] != a - T0 else x[:3] + (True,) + x[4:] for x in s]))  # an unnamed function external
        for loc in ([140], [168], [140, 172], []):
            self.assertFalse(G(u, sy=fake_syms(u, loc=loc)), loc)
        for n in COM:
            self.assertFalse(G(u, sy=fake_syms(u, com={k: v for k, v in COM.items() if k != n})), n)
            self.assertFalse(G(u, sy=fake_syms(u, com=dict(COM, **{n: COM[n] + 8}))), n)
        for n, v in DEFS:
            self.assertFalse(G(u, sy=[x if x[0] != n else x[:4] + (v + 4,) for x in s]), n)
        self.assertFalse(G(u, img=ORIG | {'_init_opslist'}))

    def test_refs(self):
        u = 'autoconf'
        for tr in (text_relocs(u, hiat=()), text_relocs(u, callat=()), text_relocs(u, hiat=(0, 0)), text_relocs(u, callat=(8, 8)), text_relocs(u) + [van(16)],
                   text_relocs(u, hiat=(4,)), text_relocs(u, hiat=(0, 0xf00b105c - T0)), text_relocs(u, hiat=(0, 0xf00b103c - T0))):
            self.assertFalse(G(u, trel=tr))
        self.assertTrue(G(u, trel=text_relocs(u, callat=(8, 12))))

    def test_data_relocs(self):
        u = 'autoconf'
        for o in PTR:
            self.assertFalse(G(u, dr=drel(drop=(o,))), o)
        for k in (dict(symbolnum=2), dict(pcrel=1), dict(length=1), dict(type=1), dict(scattered=True), dict(address=292)):
            self.assertFalse(G(u, dr=drel(**k)), k)
        self.assertFalse(G(u, dr=drel() + [van(292)]))
        self.assertFalse(G(u, dr=drel() + [van(284)]))
        n = [x[0] for x in fake_syms(u)]
        self.assertTrue(G(u, dr=drel(extern=1, symbolnum=n.index('_obio_identify'))))
        self.assertFalse(G(u, dr=drel(extern=1, symbolnum=n.index('_iommu_identify'))))

    def test_string_starts(self):
        d = b'\0\0\0\0' + b'\x07\0\0\0' + b'a\0\0\0' + b'cd\0\0' + b'\xff\xff\xff\xff' + b'x'
        self.assertEqual(X.string_starts(d, []), [8, 12])
        self.assertEqual(X.string_starts(d, [8]), [12])

    def test_data_check(self):
        l1 = lambda **k: dict(dict(byte_differences=0, references=7, refs_differ=0, refs_unverified=0), **k)
        import m5_sparc_probe as P
        o = P.OrigImg('sparc').img.read(0xf011c3d0, 988)                     # the original bytes themselves
        D = lambda b=o, r=None, g=o, l=l1(): X.data_check('autoconf', b, drel() if r is None else r, g, l)['ok']
        self.assertTrue(D())
        bad = lambda k: o[:k] + bytes([o[k] ^ 1]) + o[k + 1:]
        for k in [dict(b=bad(j)) for j in (0, 75, 80, 171, 283, 624, 736, 987)] + [dict(b=o[:987]), dict(b=o + bytes(8)), dict(b=None), dict(l=None), dict(l=l1(refs_differ=1)),
                  dict(l=l1(byte_differences=1)), dict(l=l1(references=6)), dict(l=l1(refs_unverified=1)), dict(g=o[:-8]), dict(r=[]), dict(r=drel() + [van(4)])]:
            self.assertFalse(D(**k), k.keys())

    def test_judge(self):
        u = 'autoconf'
        s = X.spec(u)
        F = [dict(names=[n], section='__TEXT,__text', range=[a - T0, a - T0 + z], image_range=[a, a + z], bytes=0, refs_differ=0, refs_unverified=0, verdict='MATCH',
                  data_sections={}) for n, a, z in s['funcs']]
        sy = fake_syms(u)
        g = X.gates(fake_ob(u, syms=sy), sy, u, ORIG, ORIG, [], words(u))
        good = dict(verdict='OBJECT_MATCH', reasons=[])
        J = lambda run=True, dep=True, comp=True, g=g, l1=good, pl=X.want_places(u), f=F, gl=True, d=True, err=True, br=0: \
            X.judge(u, run, dep, comp, g, l1, pl, f, gl, d, err, br)['status']
        self.assertEqual(J(), 'supported')
        self.assertEqual([J(run=False), J(gl=False), J(dep=False), J(comp=False), J(g=dict(g, text_refs_ok=False)), J(g=dict(g, data_relocs_ok=False))],
                         ['invalid', 'invalid', 'preprocess failed', 'compile failed', 'gate', 'gate'])
        for k in [dict(d=False), dict(err=False), dict(l1=dict(verdict='NOT_MATCH', reasons=['x'])), dict(f=F[:-1]), dict(f=[dict(F[0], bytes=4)] + F[1:]),
                  dict(f=[dict(F[0], refs_differ=1)] + F[1:]), dict(f=[dict(F[0], refs_unverified=1)] + F[1:]),
                  dict(pl={'__TEXT,__text': '0xf00b0610', '__DATA,__data': '0xf011c3d0'})]:
            self.assertEqual(J(**k), 'not supported', list(k))
        self.assertEqual(dict(X.forms_of(dict(autoconf='supported'))), {'F1': True})
        self.assertEqual(dict(X.forms_of(dict(autoconf='text and data supported, bss unverified'))), {'F1': False})

    def test_original(self):
        import collections, m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        for name, bad in (('C_EMPTY', 737), ('C_UNUSED', (632, b'SBus slot #\0')), ('C_PTRS', dict(X.C_PTRS, **{})), ('CONST_SETHI', {0xf00b105c: 0xf0000000}),
                          ('C_WORDS', dict(X.C_WORDS, **{})), ('CALLED', dict(X.CALLED, _remove_slave=['_attach_devs'])), ('OWN_COMMONS', dict(C=dict(COM, _dk_read=136)))):
            keep = getattr(X, name)
            if name == 'C_PTRS':
                bad[140] = 0xf011c3d0 + 88
            if name == 'C_WORDS':
                bad[68] = [6]
            setattr(X, name, bad)
            try:
                self.assertFalse(X.original_ok(O), name)
            finally:
                setattr(X, name, keep)
        self.assertTrue(X.original_ok(O))


if __name__ == '__main__':
    unittest.main()
