#!/usr/bin/env python3
"""test_m4_sparc_ppm.py -- plan 999: tests of m4_sparc_ppm.py (pure parts and the original facts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ppm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMG = {'_peek', '_nofault', '_printf', '_top_devinfo'}
ORIG = {'_peek', '_nofault', '_top_devinfo'}
SIZES = {'peekpoke': 736, 'memlist': 908, 'devpath': 2276, 'obio': 556, 'peekmem': 1644, 'memdev': 3184, 'devobio': 2832}
DATA_OK = {'memlist': 125, 'devpath': 530, 'obio': 480, 'peekmem': 125, 'memdev': 658, 'devobio': 1012}


def fake_syms(unit, static_ext=False):
    s = X.spec(unit)
    a0 = s['funcs'][0][1]
    out = [(n, 'SECT', '__text', (n not in s['local_text']) or static_ext, a - a0) for n, a, z in s['funcs']]
    if s['data']:
        out += [(n, 'SECT', '__data', e, o) for n, e, o in s['data']['defs']]
    if s['bss']:
        out += [(n, 'SECT', '__bss', False, 4 * k) for k, n in enumerate(s['bss']['locals'])]
    return out + [('_printf', 'UNDF', None, True, 0), ('_top_devinfo', 'COMMON', None, True, 4)]


def drel(addrs):
    return [dict(scattered=False, address=a, symbolnum=2, pcrel=0, length=2, extern=0, type=0) for a in addrs]


def fake_ob(unit, text=None, data=None, drelocs=None, talign=2, dalign=3, balign=2, bss=None, extra=None, syms=None, nodata=False):
    s = X.spec(unit)
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else SIZES[unit], flags=0,
                 align=talign, nreloc=1, relocs=[dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=6)])]
    if s['data'] and not nodata:
        ra = drel([o for o, k in s['data']['relocs']]) if drelocs is None else drelocs
        secs.append(dict(index=2, segname='__DATA', sectname='__data', size=data if data is not None else DATA_OK[unit], flags=0, align=dalign,
                         nreloc=len(ra), relocs=ra))
    if s['bss']:
        secs.append(dict(index=3, segname='__DATA', sectname='__bss', size=bss if bss is not None else s['bss']['size'], flags=1, align=balign,
                         nreloc=0, relocs=[]))
    if extra:
        secs.append(extra)
    sy = [dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(unit))]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=sy)


def bad_align(a):
    """the smallest power-of-two exponent the address is not a multiple of."""
    k = 0
    while a % (1 << k) == 0:
        k += 1
    return k


def tg(ok=True):
    return [('__TEXT,__text', 8, 0, '__DATA,__data', 4, ok)]


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual({u: sum(z for n, a, z in X.spec(u)['funcs']) for u in X.UNITS}, SIZES)
        self.assertEqual([len(b['funcs']) for b in X.BODY.values()], [6, 2, 14, 2])
        allf = [f for b in X.BODY.values() for f in b['funcs']]
        self.assertTrue(all(allf[k][1] + allf[k][2] == allf[k + 1][1] for k in range(len(allf) - 1)))
        self.assertEqual((allf[0][1], allf[-1][1] + allf[-1][2]), (X.T0, X.T1))
        self.assertEqual(sorted(a for n, a, z in allf if n in X.BODY['devpath']['local_text']),
                         [0xf00b2d58, 0xf00b2db8, 0xf00b2e94, 0xf00b3124, 0xf00b3488])
        self.assertEqual(sum(len(b['data']['strings']) for b in X.BODY.values() if b['data']), 42)
        self.assertEqual([len(b['data']['strings']) for b in X.BODY.values() if b['data']], [5, 20, 17])
        r = X.BODY['obio']['data']['relocs']
        self.assertEqual(len(r), 18)
        self.assertEqual((sum(1 for o, k in r if k == 'data'), sum(1 for o, k in r if k == 'text')), (6, 12))
        self.assertEqual([o for o, k in r][:3], [4, 12, 16])
        d = [b['data'] for b in X.BODY.values() if b['data']]
        self.assertEqual((d[0]['addr'], d[-1]['addr'] + d[-1]['orig']), X.DATA_ALL)
        self.assertTrue(all(d[k]['addr'] + d[k]['orig'] == d[k + 1]['addr'] for k in range(len(d) - 1)))
        b = [x['bss'] for x in X.BODY.values() if x['bss']]
        self.assertEqual((b[0]['addr'], b[-1]['addr'] + b[-1]['size']), X.BSS_ALL)
        md = X.spec('memdev')['data']
        self.assertEqual((md['addr'], md['orig'], md['size']), (0xf011dd20, 664, (658, 664)))
        self.assertEqual(md['defs'], [('_memlist_debug', False, 0), ('_memlistbuf', False, 4), ('_path_debug', False, 128)])
        self.assertEqual(md['strings'][5], 0xf011dda8 - 0xf011dd20)
        do = X.spec('devobio')['data']
        self.assertEqual((do['orig'], do['relocs'][0]), (1016, (536 + 4, 'data')))
        pm = X.spec('peekmem')
        self.assertEqual((pm['bss']['addr'], pm['bss']['size'], pm['bss']['users'][0]), (0xf013178c, 16, '_getmemlist'))
        self.assertEqual(X.spec('peekpoke')['data'], None)
        self.assertEqual(X.spec('devpath')['bss'], None)
        self.assertEqual(sorted({u for us in X.FORMS.values() for u in us}), sorted(X.UNITS))
        self.assertTrue(all([b for u in us for b in X.UNITS[u][1]] == list(X.BODY) for us in X.FORMS.values()))

    def test_compose(self):
        h = '/* h */\n' + X.MARK
        self.assertEqual(X.compose(h, ['a\n', 'b\n']), h + 'a\nb\n')
        with self.assertRaises(AssertionError):
            X.compose('/* h */\n', ['a\n'])
        with self.assertRaises(AssertionError):
            X.compose(h + 'x\n', ['a\n'])
        with self.assertRaises(AssertionError):
            X.compose(h, ['a\n' + X.MARK])

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual((len(runs), len(exps)), (14, 7))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                             ('sparc', '-O2', 'src/src/bsd/dev/sparc/%s.c' % u, 'stage/P999p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/bsd/dev/sparc/%s.c' % u]))
        self.assertEqual(exps[0], 'EXPECT P999p01__P__peekpoke.o')
        for bad in ('00', '13', '1'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_gates(self):
        for unit in X.UNITS:
            s = X.spec(unit)
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg())
            self.assertTrue(X.gate_ok(g), (unit, g))
            self.assertEqual((g['commons'], g['undefined']), (['_top_devinfo'], ['_printf']))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg(False))))          # targets_inside
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, text=SIZES[unit] - 4), fake_syms(unit), unit, ORIG, IMG, tg())))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, talign=bad_align(s['funcs'][0][1])), fake_syms(unit), unit, ORIG, IMG, tg())))
            ss = fake_syms(unit, static_ext=True)
            if s['local_text']:
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, syms=ss), ss, unit, ORIG, IMG, tg())))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_x', 'COMMON', None, True, 4)], unit, ORIG, IMG, tg())))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_y', 'UNDF', None, True, 4)], unit, ORIG, IMG, tg())))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, extra=dict(index=4, segname='__DATA', sectname='__const', size=4, flags=0, align=2,
                                                                         nreloc=0, relocs=[])), fake_syms(unit), unit, ORIG, IMG, tg())))
            if s['data']:
                lo, hi = s['data']['size']
                for d in sorted({lo, hi}):
                    self.assertTrue(X.gate_ok(X.gates(fake_ob(unit, data=d), fake_syms(unit), unit, ORIG, IMG, tg())), (unit, d))
                for d in (lo - 1, hi + 1, hi + 4):
                    self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, data=d), fake_syms(unit), unit, ORIG, IMG, tg())), (unit, d))
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, nodata=True), fake_syms(unit), unit, ORIG, IMG, tg())))
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, dalign=bad_align(s['data']['addr'])), fake_syms(unit), unit, ORIG, IMG, tg())))
                n0 = [n for n, e, o in s['data']['defs'] if not e][0]
                sy = [x for x in fake_syms(unit) if x[0] != n0] + [(n0, 'SECT', '__data', False, 8)]
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, syms=sy), sy, unit, ORIG, IMG, tg())))                 # word elsewhere
                sy = [x for x in fake_syms(unit) if x[0] != n0] + [(n0, 'SECT', '__data', True, 0)]
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, syms=sy), sy, unit, ORIG, IMG, tg())))                 # local made external
                ra = [o for o, k in s['data']['relocs']]
                if ra:
                    self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, drelocs=drel(ra[:-1])), fake_syms(unit), unit, ORIG, IMG, tg())))
                    self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, drelocs=drel(ra[:-1] + [ra[-1] + 4])), fake_syms(unit), unit, ORIG, IMG, tg())))
                else:
                    self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, drelocs=drel([4])), fake_syms(unit), unit, ORIG, IMG, tg())))
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG | {n0}, tg())))      # local = image name
            if s['bss']:
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, bss=s['bss']['size'] + 4), fake_syms(unit), unit, ORIG, IMG, tg())))
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, balign=bad_align(s['bss']['addr'])), fake_syms(unit), unit, ORIG, IMG, tg())))
                sy = [x for x in fake_syms(unit) if x[2] != '__bss' or x[0] != s['bss']['locals'][0]]
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, syms=sy), sy, unit, ORIG, IMG, tg())))
                sy = fake_syms(unit) + [('_extra_bss', 'SECT', '__bss', False, 0)]
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, syms=sy), sy, unit, ORIG, IMG, tg())))
                g2 = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg())
                self.assertEqual([n for o, n in g2['bss_local_order']], s['bss']['locals'])
            else:
                sy = fake_syms(unit) + [('_z', 'SECT', '__bss', False, 0)]
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, syms=sy), sy, unit, ORIG, IMG, tg())))
        s = fake_syms('memlist')
        self.assertFalse(X.gate_ok(X.gates(fake_ob('peekmem', syms=s), s, 'peekmem', ORIG, IMG, tg())))
        self.assertEqual([bad_align(a) for a in (0xf00b25d0, 0xf00b2c3c, 0xf011dfb8, 0xf013178c)], [5, 3, 4, 3])

    def test_no_extern_to_local(self):
        unit = 'devpath'
        ob = fake_ob(unit)
        lidx = [i for i, y in enumerate(ob['symbols']) if y['kind'] == 'SECT' and not y['ext']]
        ob['sections'][0]['relocs'].append(dict(scattered=False, address=12, symbolnum=lidx[0], pcrel=1, length=2, extern=1, type=6))
        self.assertFalse(X.gate_ok(X.gates(ob, fake_syms(unit), unit, ORIG, IMG, tg())))

    def _orig(self, unit):
        import m5_sparc_probe as P
        s = X.spec(unit)['data']
        return P.OrigImg('sparc').img.read(s['addr'], s['orig'])

    def _masked(self, o, n, ra):
        b = bytearray(o[:n])
        for a in ra:
            b[a:a + 4] = bytes(4)
        return bytes(b)

    def test_data_check(self):
        for unit in ('memlist', 'devpath', 'obio', 'memdev', 'devobio'):
            s = X.spec(unit)['data']
            o = self._orig(unit)
            ra = [x for x, k in s['relocs']]
            l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=len(ra))
            lo, hi = s['size']
            valid = [n for n in range(lo, hi + 1) if o[n:] == bytes(len(o) - n)]
            self.assertEqual(valid, [1015, 1016] if unit == 'devobio' else list(range(lo, hi + 1)))
            for n in valid:
                r = X.data_check(unit, self._masked(o, n, ra), drel(ra), o, l1)
                self.assertTrue(r['ok'], (unit, n, r))
                self.assertEqual(r['uncovered'], s['orig'] - n)
            for n in sorted({lo - 1, valid[0] - 1}):
                self.assertFalse(X.data_check(unit, self._masked(o, n, ra), drel(ra), o, l1)['ok'], (unit, n))
            lo = valid[0]
            b = bytearray(self._masked(o, lo, ra)); b[0] = 1
            self.assertFalse(X.data_check(unit, bytes(b), drel(ra), o, l1)['ok'])                     # the debug word
            k = s['strings'][-1]
            b = bytearray(self._masked(o, lo, ra)); b[k] ^= 0x20
            self.assertFalse(X.data_check(unit, bytes(b), drel(ra), o, l1)['ok'])                     # a string
            self.assertFalse(X.data_check(unit, self._masked(o, lo, ra), drel(ra), o, None)['ok'])
            self.assertFalse(X.data_check(unit, self._masked(o, lo, ra), drel(ra), o, dict(l1, references=len(ra) + 1))['ok'])
            self.assertFalse(X.data_check(unit, self._masked(o, lo, ra), drel(ra), o, dict(l1, refs_unverified=1))['ok'])
            self.assertFalse(X.data_check(unit, self._masked(o, lo, ra), drel(ra + [s['strings'][0]]), o, dict(l1, references=len(ra) + 1))['ok'])
            self.assertFalse(X.data_check(unit, self._masked(o, lo, ra), drel(ra), o[:-4], l1)['ok'])
            self.assertFalse(X.data_check(unit, None, [], o, l1)['ok'])
        self.assertTrue(X.data_check('peekpoke', None, [], None, None)['ok'])
        self.assertFalse(X.data_check('peekpoke', b'\0' * 4, [], None, None)['ok'])
        o = self._orig('devobio')                                                # D12: the obio word sits 8 B after the devpath strings
        self.assertEqual((o[530:536], o[532:536]), (b'\0' * 6, b'\0' * 4))

    def _functions(self, unit, bss=False):
        s = X.spec(unit)
        a0 = s['funcs'][0][1]
        users = s['bss']['users'] if s['bss'] else []
        f = []
        for n, a, z in s['funcs']:
            ds = {}
            if n in users:
                ds['__DATA,__bss'] = 'unverified' if bss else 'ok'
            f.append(dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + z], image_range=[a, a + z],
                          verdict='MATCH_UNVERIFIED' if bss and n in users else 'MATCH', bytes=0, refs_differ=0, refs_unverified=0,
                          data_sections=ds))
        return f

    def test_judge(self):
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        nm = dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified'])
        for unit in X.UNITS:
            s = X.spec(unit)
            nb = len(s['bss']['users']) if s['bss'] else 0
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg())
            f = self._functions(unit)
            fb = self._functions(unit, bss=True)
            pl = X.want_places(unit)
            self.assertEqual(sorted(pl), sorted(['__TEXT,__text'] + (['__DATA,__data'] if s['data'] else []) + (['__DATA,__bss'] if s['bss'] else [])))
            self.assertTrue(X.judge(unit, True, True, True, g, ok, pl, f, True, True, True, nb)['supported'])
            r = X.judge(unit, True, True, True, g, nm, pl, fb, True, True, True, nb)
            if s['bss']:
                self.assertEqual((r['status'], r['supported'], r['text_data_supported']), ('text and data supported, bss unverified', False, True))
                self.assertFalse(X.judge(unit, True, True, True, g, nm, pl, fb, True, True, False, nb)['text_data_supported'])
                self.assertFalse(X.judge(unit, True, True, True, g, nm, pl, fb, True, True, True, nb - 1)['text_data_supported'])
                self.assertFalse(X.judge(unit, True, True, True, g, nm, pl, fb, True, False, True, nb)['text_data_supported'])
                self.assertFalse(X.judge(unit, True, True, True, g, dict(nm, reasons=nm['reasons'] + ['x']), pl, fb, True, True, True, nb)['text_data_supported'])
                other = [k for k, (n, a, z) in enumerate(s['funcs']) if n not in s['bss']['users']]
                if other:
                    f4 = copy.deepcopy(fb); f4[other[0]]['data_sections']['__DATA,__bss'] = 'unverified'; f4[other[0]]['verdict'] = 'MATCH_UNVERIFIED'
                    self.assertFalse(X.judge(unit, True, True, True, g, nm, pl, f4, True, True, True, nb + 1)['text_data_supported'])
                pl2 = dict(pl); pl2['__DATA,__bss'] = hex(s['bss']['addr'] + 4)
                self.assertFalse(X.judge(unit, True, True, True, g, ok, pl2, f, True, True, True, nb)['supported'])
            else:
                self.assertEqual(r['status'], 'not supported')
            self.assertFalse(X.judge(unit, True, True, True, g, ok, pl, f, True, True, False, nb)['supported'])
            self.assertFalse(X.judge(unit, True, True, True, g, ok, pl, f, True, False, True, nb)['supported'])
            self.assertEqual(X.judge(unit, True, True, True, g, ok, pl, f, False, True, True, nb)['status'], 'invalid')
            self.assertEqual(X.judge(unit, False, True, True, g, ok, pl, f, True, True, True, nb)['status'], 'invalid')
            self.assertEqual(X.judge(unit, True, False, False, g, ok, pl, f, True, True, True, nb)['status'], 'preprocess failed')
            self.assertEqual(X.judge(unit, True, True, False, g, ok, pl, f, True, True, True, nb)['status'], 'compile failed')
            g2 = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg(False))
            self.assertEqual(X.judge(unit, True, True, True, g2, ok, pl, f, True, True, True, nb)['status'], 'gate')
            f2 = copy.deepcopy(f); f2[-1]['refs_differ'] = 1
            self.assertFalse(X.judge(unit, True, True, True, g, ok, pl, f2, True, True, True, nb)['supported'])
            f3 = copy.deepcopy(f); f3[0]['names'] = ['_other']
            self.assertFalse(X.judge(unit, True, True, True, g, ok, pl, f3, True, True, True, nb)['supported'])
            self.assertFalse(X.judge(unit, True, True, True, g, ok, pl, f[:-1], True, True, True, nb)['supported'])
            pl3 = dict(pl); pl3['__TEXT,__text'] = hex(s['funcs'][0][1] + 4)
            self.assertFalse(X.judge(unit, True, True, True, g, ok, pl3, f, True, True, True, nb)['supported'])

    def test_forms(self):
        st = {u: 'supported' for u in X.UNITS}
        self.assertEqual(list(X.forms_of(st).values()), [True] * 4)
        st['peekpoke'] = 'text and data supported, bss unverified'
        st['memlist'] = 'text and data supported, bss unverified'
        st['devobio'] = 'not supported'
        self.assertEqual(dict(X.forms_of(st)), dict(F4=True, PM=True, MD1=True, D12=False))
        st['obio'] = 'gate'
        self.assertEqual(dict(X.forms_of(st)), dict(F4=False, PM=False, MD1=False, D12=False))

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        saved = copy.deepcopy(X.BODY)
        try:
            X.BODY['devpath']['local_text'] = X.BODY['devpath']['local_text'][:4]     # an unnamed static claimed named
            self.assertFalse(X.original_ok(O))
            X.BODY.clear(); X.BODY.update(copy.deepcopy(saved))
            X.BODY['devpath']['local_text'] = X.BODY['devpath']['local_text'] + ['_path_to_nodeid']   # a named one claimed unnamed
            self.assertFalse(X.original_ok(O))
            X.BODY.clear(); X.BODY.update(copy.deepcopy(saved))
            del X.BODY['obio']['data']['strings'][-1]                                  # its bytes are not zero then
            self.assertFalse(X.original_ok(O))
            X.BODY.clear(); X.BODY.update(copy.deepcopy(saved))
            X.BODY['obio']['data']['relocs'] = X.BODY['obio']['data']['relocs'][:-1]
            self.assertFalse(X.original_ok(O))
            X.BODY.clear(); X.BODY.update(copy.deepcopy(saved))
            X.BODY['memlist']['data']['strings'][0] += 1                               # not the start of a string
            self.assertFalse(X.original_ok(O))
        finally:
            X.BODY.clear(); X.BODY.update(saved)
        self.assertTrue(X.original_ok(O))

    def test_base(self):
        self.assertEqual(X.base_sha(), X.BASE_SHA)
        self.assertEqual(len(X.base_check()), 922)


if __name__ == '__main__':
    unittest.main(verbosity=2)
