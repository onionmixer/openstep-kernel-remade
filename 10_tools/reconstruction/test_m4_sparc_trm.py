#!/usr/bin/env python3
"""test_m4_sparc_trm.py -- plan 1011: tests of m4_sparc_trm.py (pure parts and the original facts; expectations rebuilt here, negative
cases; ported from test_m4_sparc_fsm.py with the unit without data and the jump-table gate added)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_trm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMG = {'_cpuid', '_active_threads', '_need_ast', '_printf', '_panic', '_stab_only'}
ORIG = {'_cpuid', '_active_threads', '_need_ast', '_printf', '_panic'}
TEXT = {'trap': 11368, 'traph': 10436, 'trapt': 932}
DLEN = {'trap': 3224, 'traph': 3224}
STATIC_DATA = ('_tb_prev', 2332)                     # a provisional local data name at the unnamed zero word


def fake_syms(unit, static_ext=False, local_data=True):
    s = X.spec(unit)
    a0 = s['funcs'][0][1]
    out = [(n, 'SECT', '__text', (n not in s['local_text']) or static_ext, a - a0) for n, a, z in s['funcs']]
    if s['data'] is not None:
        out += [(n, 'SECT', '__data', True, o) for n, e, o in s['data']['defs']]
        if local_data:
            out += [(STATIC_DATA[0], 'SECT', '__data', False, STATIC_DATA[1])]
    return out + [('_printf', 'UNDF', None, True, 0), ('_panic', 'UNDF', None, True, 0), ('_need_ast', 'COMMON', None, True, 4)]


def drel(o):
    return dict(scattered=False, address=o, symbolnum=2, pcrel=0, length=2, extern=0, type=0)


def jrel(o, **k):
    r = dict(scattered=False, address=o, symbolnum=1, pcrel=0, length=2, extern=0, type=0)
    r.update(k)
    return r


def fake_ob(unit, text=None, talign=2, dalign=3, dsize=None, drelocs=None, extra=None, syms=None, dflags=0, nodata=None, jrelocs=None):
    s = X.spec(unit)
    if nodata is None:
        nodata = s['data'] is None
    jr = jrelocs if jrelocs is not None else [jrel(o) for o in s['jt']]
    tr = [dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=5)] + jr
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else TEXT[unit], flags=0, addr=0,
                 align=talign, nreloc=len(tr), relocs=tr)]
    if not nodata:
        dr = drelocs if drelocs is not None else ([drel(o) for o in s['data']['relocs']] if s['data'] is not None else [])
        secs.append(dict(index=2, segname='__DATA', sectname='__data', size=dsize if dsize is not None else DLEN.get(unit, 8), flags=dflags,
                         addr=TEXT[unit], align=dalign, nreloc=len(dr), relocs=dr))
    if extra:
        secs.append(extra)
    sy = [dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(unit))]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=sy)


def bad_align(a):
    k = 0
    while a % (1 << k) == 0:
        k += 1
    return k


def tg(ok=True):
    return [('__DATA,__data', 28, 0, '__DATA,__data', 208, ok)]


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual({u: sum(z for n, a, z in X.spec(u)['funcs']) for u in X.UNITS}, TEXT)
        self.assertEqual([len(b['funcs']) for b in X.BODY.values()], [18, 3])
        allf = [f for b in X.BODY.values() for f in b['funcs']]
        self.assertTrue(all(allf[k][1] + allf[k][2] == allf[k + 1][1] for k in range(len(allf) - 1)))
        self.assertEqual((allf[0][1], allf[-1][1] + allf[-1][2]), (X.T0, X.T1))
        self.assertEqual([a for n, a, z in allf if n in X.UNNAMED], [0xf00a96f0, 0xf00a975c, 0xf00a9fdc])
        self.assertEqual(allf[18][1], 0xf00a9ee4)
        self.assertEqual({u: X.spec(u)['data'] and X.spec(u)['data']['size'] for u in X.UNITS}, {'trap': (3222, 3224), 'traph': (3222, 3224), 'trapt': None})
        self.assertEqual({u: (len(X.spec(u)['data']['defs']), len(X.spec(u)['data']['relocs']), len(X.spec(u)['data']['strings'])) for u in ('trap', 'traph')},
                         {'trap': (11, 48, 128), 'traph': (11, 48, 128)})
        self.assertEqual(X.spec('trap')['jt'], X.spec('traph')['jt'])
        jt = X.spec('trap')['jt']
        self.assertEqual((len(jt), jt[0], jt[5], jt[6], jt[23], jt[24], jt[-1]),
                         (46, 0xf00a7754 - X.T0 + 48, 0xf00a7754 - X.T0 + 68, 0xf00a8b54 - X.T0 + 76, 0xf00a8b54 - X.T0 + 144,
                          0xf00a9c44 - X.T0 + 248, 0xf00a9c44 - X.T0 + 332))
        self.assertEqual(X.spec('trapt')['jt'], [])
        self.assertEqual(sorted({u for us in X.FORMS.values() for u in us}), sorted(X.UNITS))
        self.assertTrue(all([b for u in us for b in X.UNITS[u][1]] == list(X.BODY) for us in X.FORMS.values()))
        self.assertEqual({u: X.want_places(u) for u in X.UNITS}, {'trap': {'__TEXT,__text': '0xf00a7620', '__DATA,__data': '0xf011b360'},
                                                                 'traph': {'__TEXT,__text': '0xf00a7620', '__DATA,__data': '0xf011b360'},
                                                                 'trapt': {'__TEXT,__text': '0xf00a9ee4'}})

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
        self.assertEqual((len(runs), len(exps)), (6, 3))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                             ('sparc', '-O2', 'src/src/machdep/sparc/%s.c' % u, 'stage/P1011p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % u]))
            self.assertFalse(any(w.startswith('-W') for w in c))
            self.assertTrue('-fwritable-strings' in c and '-traditional-cpp' in c)
        self.assertEqual(exps, ['EXPECT P1011p01__TR__trap.o', 'EXPECT P1011p01__TH__traph.o', 'EXPECT P1011p01__TT__trapt.o'])
        self.assertEqual(X.commands_from(g, '20')[1][0], 'EXPECT P1011p20__TR__trap.o')
        for bad in ('00', '21', '1'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_gates_data_units(self):
        for unit in ('trap', 'traph'):
            s = X.spec(unit)
            G = lambda ob=None, sy=None, orig=ORIG, img=IMG, t=None: X.gate_ok(X.gates(ob or fake_ob(unit, syms=sy), sy or fake_syms(unit), unit, orig, img,
                                                                                      t or tg()))
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg())
            self.assertTrue(X.gate_ok(g), (unit, g))
            self.assertEqual((g['commons'], g['undefined'], g['jump_table_problems'], g['text_vanilla_other']),
                             ([('_need_ast', 4)], ['_panic', '_printf'], [], []))
            self.assertTrue(G(sy=fake_syms(unit, local_data=False)))
            self.assertFalse(G(t=tg(False)))                                                       # targets_inside
            self.assertFalse(G(ob=fake_ob(unit, text=TEXT[unit] - 4)))
            self.assertFalse(G(ob=fake_ob(unit, talign=bad_align(s['funcs'][0][1]))))
            self.assertFalse(G(ob=fake_ob(unit, dalign=bad_align(s['data']['addr']))))
            self.assertFalse(G(ob=fake_ob(unit, dsize=3232)))
            self.assertFalse(G(ob=fake_ob(unit, dsize=3221)))
            self.assertTrue(G(ob=fake_ob(unit, dsize=3222)))
            self.assertFalse(G(ob=fake_ob(unit, dflags=1)))                                        # zero-fill, not __data
            self.assertFalse(G(ob=fake_ob(unit, nodata=True)))
            for sect, seg, fl in (('__bss', '__DATA', 1), ('__const', '__TEXT', 0), ('__cstring', '__TEXT', 2)):
                self.assertFalse(G(ob=fake_ob(unit, extra=dict(index=3, segname=seg, sectname=sect, size=4, flags=fl, align=2, nreloc=0, relocs=[], addr=0))))
            r = s['data']['relocs']
            self.assertFalse(G(ob=fake_ob(unit, drelocs=[drel(o) for o in r[1:]])))               # one missing
            self.assertFalse(G(ob=fake_ob(unit, drelocs=[drel(o) for o in r] + [drel(0)])))       # one extra
            ss = fake_syms(unit, static_ext=True)
            self.assertFalse(G(ob=fake_ob(unit, syms=ss), sy=ss))                                  # the static made external
            d0 = s['data']['defs'][0]
            self.assertFalse(G(sy=[x for x in fake_syms(unit) if x[0] != d0[0]]))
            self.assertFalse(G(sy=[x for x in fake_syms(unit) if x[0] != d0[0]] + [(d0[0], 'SECT', '__data', True, d0[2] + 4)]))
            self.assertFalse(G(sy=[x for x in fake_syms(unit) if x[0] != d0[0]] + [(d0[0], 'SECT', '__data', False, d0[2])]))
            self.assertFalse(G(sy=fake_syms(unit) + [('_extra', 'SECT', '__data', True, 0)]))
            self.assertFalse(G(sy=fake_syms(unit) + [('_l', 'SECT', '__data', False, DLEN[unit])]))   # local outside
            self.assertFalse(G(img=IMG | {STATIC_DATA[0]}))                                          # a local named like an image symbol
            self.assertFalse(G(sy=fake_syms(unit) + [('_x', 'COMMON', None, True, 4)]))
            self.assertFalse(G(sy=fake_syms(unit) + [('_y', 'UNDF', None, True, 0)]))
            self.assertFalse(G(sy=fake_syms(unit) + [('_cpuid', 'UNDF', None, True, 4)]))
            self.assertFalse(G(sy=fake_syms(unit) + [('_cpuid', 'UNDF', None, False, 0)]))
            self.assertTrue(G(sy=fake_syms(unit) + [('_cpuid', 'COMMON', None, True, 8), ('_active_threads', 'UNDF', None, True, 0)]))
            self.assertFalse(G(sy=fake_syms(unit) + [('_d', 'SECT', '__bss', False, 0)]))
            self.assertFalse(G(sy=fake_syms(unit) + [fake_syms(unit)[1]]))                         # duplicate name

    def test_jump_tables(self):
        for unit in ('trap', 'traph'):
            jt = X.spec(unit)['jt']
            J = lambda rs: X.jt_check(fake_ob(unit, jrelocs=rs), unit)
            self.assertEqual(J([jrel(o) for o in jt]), (True, [], []))
            self.assertFalse(J([jrel(o) for o in jt[1:]])[0])                                     # one missing
            self.assertFalse(J([jrel(o) for o in jt] + [jrel(jt[3])])[0])                         # duplicated
            for k in (dict(pcrel=1), dict(length=1), dict(extern=1), dict(symbolnum=2)):
                self.assertFalse(J([jrel(jt[0], **k)] + [jrel(o) for o in jt[1:]])[0], k)
            self.assertTrue(J([jrel(jt[0], scattered=True, value=100)] + [jrel(o) for o in jt[1:]])[0])       # scattered into __text
            self.assertFalse(J([jrel(jt[0], scattered=True, value=TEXT[unit] + 4)] + [jrel(o) for o in jt[1:]])[0])
            ok, prob, other = J([jrel(o) for o in jt] + [jrel(4)])
            self.assertEqual((ok, other), (True, [4]))                                               # other text VANILLA: diagnostic only
            self.assertTrue(X.gate_ok(X.gates(fake_ob(unit, jrelocs=[jrel(o) for o in jt] + [jrel(4)]), fake_syms(unit), unit, ORIG, IMG, tg())))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, jrelocs=[jrel(o) for o in jt[:-1]]), fake_syms(unit), unit, ORIG, IMG, tg())))
        self.assertEqual(X.jt_check(fake_ob('trapt'), 'trapt'), (True, [], []))

    def test_gates_no_data_unit(self):
        unit = 'trapt'
        s = X.spec(unit)
        G = lambda ob=None, sy=None, orig=ORIG, img=IMG, t=None: X.gate_ok(X.gates(ob or fake_ob(unit, syms=sy), sy or fake_syms(unit), unit, orig, img,
                                                                                  t or [('__TEXT,__text', 0, 0, '__TEXT,__text', 4, True)]))
        g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, [])
        self.assertTrue(X.gate_ok(g), g)
        self.assertEqual((g['data_size'], g['local_data']), (None, []))
        self.assertFalse(G(ob=fake_ob(unit, nodata=False)))                                      # a __data section
        self.assertFalse(G(ob=fake_ob(unit, text=TEXT[unit] + 4)))
        self.assertFalse(G(ob=fake_ob(unit, talign=bad_align(s['funcs'][0][1]))))
        self.assertFalse(G(ob=fake_ob(unit, extra=dict(index=2, segname='__DATA', sectname='__bss', size=4, flags=1, align=2, nreloc=0, relocs=[], addr=0))))
        self.assertFalse(G(ob=fake_ob(unit, extra=dict(index=2, segname='__TEXT', sectname='__cstring', size=4, flags=2, align=0, nreloc=0, relocs=[], addr=0))))
        self.assertFalse(G(sy=fake_syms(unit) + [('_x', 'SECT', '__data', False, 0)]))           # a data definition
        self.assertFalse(G(sy=fake_syms(unit) + [('_trap_type', 'SECT', '__data', True, 0)]))
        ss = fake_syms(unit, static_ext=True)
        self.assertFalse(G(ob=fake_ob(unit, syms=ss), sy=ss))                                      # the static made external
        self.assertFalse(G(t=[('__TEXT,__text', 0, 0, '__TEXT,__text', 4000, False)]))
        self.assertEqual(bad_align(0xf00a9ee4), 3)                                              # 4-aligned, not 8: a __text align of 3 fails

    def test_no_extern_to_local(self):
        for unit in X.UNITS:
            ob = fake_ob(unit)
            lidx = [i for i, y in enumerate(ob['symbols']) if y['kind'] == 'SECT' and not y['ext']]
            ob['sections'][0]['relocs'].append(dict(scattered=False, address=12, symbolnum=lidx[0], pcrel=1, length=2, extern=1, type=5))
            self.assertFalse(X.gate_ok(X.gates(ob, fake_syms(unit), unit, ORIG, IMG, tg())), unit)

    def _orig(self, unit):
        s = X.spec(unit)['data']
        b = bytearray(s['orig'])
        for k in s['strings']:
            b[k:k + 2] = b'ab'
        for o in s['relocs']:
            b[o:o + 4] = b'\xf0\x11\xb4\x30'
        return bytes(b)

    def test_data_check(self):
        l1 = lambda n: dict(byte_differences=0, references=n, refs_differ=0, refs_unverified=0)
        for unit in ('trap', 'traph'):
            s = X.spec(unit)['data']
            o = self._orig(unit)
            R = [drel(x) for x in s['relocs']]
            db = bytearray(o)
            for x in s['relocs']:
                db[x:x + 4] = b'\0\0\0\x10'
            db = bytes(db)
            self.assertTrue(X.data_check(unit, db, R, o, l1(len(R)))['ok'], unit)
            self.assertTrue(X.data_check(unit, db[:3222], R, o, l1(len(R)))['ok'])
            self.assertFalse(X.data_check(unit, db[:3221], R, o, l1(len(R)))['ok'])
            self.assertFalse(X.data_check(unit, db + bytes(8), R, o, l1(len(R)))['ok'])
            b = bytearray(db); b[s['strings'][1]] ^= 1
            self.assertFalse(X.data_check(unit, bytes(b), R, o, l1(len(R)))['ok'])
            self.assertFalse(X.data_check(unit, db, R, o, None)['ok'])
            self.assertFalse(X.data_check(unit, db, R, o, dict(l1(len(R)), refs_differ=1))['ok'])
            self.assertFalse(X.data_check(unit, db, R, o, l1(len(R) + 1))['ok'])
            self.assertFalse(X.data_check(unit, db, R, o[:-8], l1(len(R)))['ok'])
            self.assertFalse(X.data_check(unit, None, [], o, None)['ok'])
            self.assertFalse(X.data_check(unit, db, R[1:], o, l1(len(R) - 1))['ok'])
            self.assertFalse(X.data_check(unit, db, [dict(R[0], pcrel=1)] + R[1:], o, l1(len(R)))['ok'])
            o2 = o[:-2] + b'\1\0'
            self.assertFalse(X.data_check(unit, db[:3222], R, o2, l1(len(R)))['ok'])                # a non-zero byte in the uncovered tail
        self.assertTrue(X.data_check('trapt', None, [], None, None)['ok'])
        self.assertFalse(X.data_check('trapt', b'\0' * 8, [], None, None)['ok'])
        self.assertFalse(X.data_check('trapt', None, [drel(0)], None, None)['ok'])

    def _functions(self, unit):
        s = X.spec(unit)
        a0 = s['funcs'][0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + z], image_range=[a, a + z], verdict='MATCH', bytes=0,
                     refs_differ=0, refs_unverified=0, data_sections={}) for n, a, z in s['funcs']]

    def test_judge(self):
        for unit in X.UNITS:
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg() if unit != 'trapt' else [])
            P = X.want_places(unit)
            ok = dict(verdict='OBJECT_MATCH', reasons=[])
            J = lambda **k: X.judge(unit, k.get('run', True), k.get('dep', True), k.get('comp', True), k.get('g', g), k.get('l1', ok), k.get('pl', P),
                                    k.get('f', self._functions(unit)), k.get('glob', True), k.get('data', True), k.get('err', True))['status']
            self.assertEqual(J(), 'supported', unit)
            self.assertEqual(J(run=False), 'invalid')
            self.assertEqual(J(glob=False), 'invalid')
            self.assertEqual(J(dep=False), 'preprocess failed')
            self.assertEqual(J(comp=False), 'compile failed')
            self.assertEqual(J(g=dict(g, sections_ok=False)), 'gate')
            self.assertEqual(J(g=dict(g, jump_tables_ok=False)), 'gate')
            self.assertEqual(J(data=False), 'not supported')
            self.assertEqual(J(err=False), 'not supported')
            self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=['x'])), 'not supported')
            self.assertEqual(J(pl=dict(P, **{'__DATA,__data': hex(0xf011b368)})), 'not supported')
            f = self._functions(unit); f[0] = dict(f[0], verdict='NOT_MATCH', bytes=4)
            self.assertEqual(J(f=f), 'not supported')
            f = self._functions(unit)[:-1]
            self.assertEqual(J(f=f), 'not supported')
        self.assertEqual(X.forms_of({'trap': 'supported', 'traph': 'supported', 'trapt': 'not supported'}), {'T1': True, 'T2': False})
        self.assertEqual(X.forms_of({'trap': 'gate', 'traph': 'supported', 'trapt': 'supported'}), {'T1': False, 'T2': True})

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        self.assertEqual(O.img.read(X.D0, 24), X.SCCS)
        self.assertEqual(int.from_bytes(O.img.read(0xf00a7784, 4), 'big'), 0xf00a77cc)             # _get_faulttype's first table word
        self.assertEqual(int.from_bytes(O.img.read(0xf00a9d3c, 4), 'big'), 0xf00a9d94)             # _simulate_unimp's first table word

    def test_vid(self):
        self.assertEqual((X.vid('01'), X.vid('20')), ('p01', 'p20'))
        for bad in ('00', '21', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)


if __name__ == '__main__':
    unittest.main()
