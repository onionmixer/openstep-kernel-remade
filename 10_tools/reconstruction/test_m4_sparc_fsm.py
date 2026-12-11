#!/usr/bin/env python3
"""test_m4_sparc_fsm.py -- plan 1004: tests of m4_sparc_fsm.py (pure parts and the original facts; expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_fsm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMG = {'_hostid', '_utimersp', '_active_threads', '_fpu_exists', '_kalloc', '_stab_only'}
ORIG = {'_hostid', '_utimersp', '_active_threads', '_fpu_exists', '_kalloc'}
TEXT = {'fsysmem': 2416, 'fpu': 984, 'fsysmemfpu': 3400}
DLEN = {'fsysmem': 2920, 'fpu': 112, 'fsysmemfpu': 3032}


def fake_syms(unit, static_ext=False, local_data=True):
    s = X.spec(unit)
    a0 = s['funcs'][0][1]
    out = [(n, 'SECT', '__text', (n not in s['local_text']) or static_ext, a - a0) for n, a, z in s['funcs']]
    out += [(n, 'SECT', '__data', True, o) for n, e, o in s['data']['defs']]
    if local_data and 'F' in s['bodies']:
        out += [('_devtab', 'SECT', '__data', False, 1252)]
    return out + [('_kalloc', 'UNDF', None, True, 0), ('_fpu_exists', 'UNDF', None, True, 0), ('_hostid', 'COMMON', None, True, 4)]


def drel(o):
    return dict(scattered=False, address=o, symbolnum=2, pcrel=0, length=2, extern=0, type=0)


def fake_ob(unit, text=None, talign=2, dalign=3, dsize=None, drelocs=None, extra=None, syms=None, dflags=0, nodata=False):
    s = X.spec(unit)
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else TEXT[unit], flags=0,
                 align=talign, nreloc=1, relocs=[dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=6)])]
    if not nodata:
        dr = drelocs if drelocs is not None else [drel(o) for o in s['data']['relocs']]
        secs.append(dict(index=2, segname='__DATA', sectname='__data', size=dsize if dsize is not None else DLEN[unit], flags=dflags,
                         align=dalign, nreloc=len(dr), relocs=dr))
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
    return [('__DATA,__data', 1252, 0, '__DATA,__data', 1352, ok)]


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual({u: sum(z for n, a, z in X.spec(u)['funcs']) for u in X.UNITS}, TEXT)
        self.assertEqual([len(b['funcs']) for b in X.BODY.values()], [8, 2, 6])
        allf = [f for b in X.BODY.values() for f in b['funcs']]
        self.assertTrue(all(allf[k][1] + allf[k][2] == allf[k + 1][1] for k in range(len(allf) - 1)))
        self.assertEqual((allf[0][1], allf[-1][1] + allf[-1][2]), (X.T0, X.T1))
        self.assertEqual([a for n, a, z in allf if n in X.UNNAMED], [0xf00981d0, 0xf0098348])
        self.assertEqual([allf[8][1], allf[10][1]], [0xf0098a44, 0xf0098ab0])
        self.assertEqual({u: X.spec(u)['data']['size'] for u in X.UNITS}, {'fsysmem': (2920, 2920), 'fpu': (107, 112), 'fsysmemfpu': (3027, 3032)})
        self.assertEqual({u: X.spec(u)['data']['addr'] for u in X.UNITS}, {'fsysmem': 0xf0112910, 'fpu': 0xf0113478, 'fsysmemfpu': 0xf0112910})
        self.assertEqual({u: (len(X.spec(u)['data']['defs']), len(X.spec(u)['data']['relocs']), len(X.spec(u)['data']['strings'])) for u in X.UNITS},
                         {'fsysmem': (28, 110, 68), 'fpu': (1, 0, 3), 'fsysmemfpu': (29, 110, 71)})
        j = X.spec('fsysmemfpu')['data']['defs']
        self.assertEqual([x for x in j if x[0] in ('_report_ce', '_efervalue', '_fp_ctxp', '_sbus_numslots')],
                         [('_efervalue', True, 2916), ('_fp_ctxp', True, 2920), ('_report_ce', True, 2912), ('_sbus_numslots', True, 36)])
        self.assertEqual(X.spec('fpu')['data']['strings'], [8, 48, 72])
        self.assertEqual(sorted({u for us in X.FORMS.values() for u in us}), sorted(X.UNITS))
        self.assertTrue(all([b for u in us for b in X.UNITS[u][1]] == list(X.BODY) for us in X.FORMS.values()))
        self.assertFalse(any(X.UNITS[u][1] == ['M'] or X.UNITS[u][1][0] == 'M' for u in X.UNITS))   # plan 1004.4: M only with F

    def test_compose(self):
        h = '/* h */\n' + X.MARK
        self.assertEqual(X.compose(h, ['a\n', 'b\n', 'c\n']), h + 'a\nb\nc\n')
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
        self.assertEqual((len(runs), len(exps)), (6, 3))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                             ('sparc', '-O2', 'src/src/machdep/sparc/%s.c' % u, 'stage/P1004p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % u]))
        self.assertEqual(exps, ['EXPECT P1004p01__FM__fsysmem.o', 'EXPECT P1004p01__P__fpu.o', 'EXPECT P1004p01__FMP__fsysmemfpu.o'])
        self.assertEqual(X.commands_from(g, '15')[1][0], 'EXPECT P1004p15__FM__fsysmem.o')
        for bad in ('00', '16', '1'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_gates(self):
        for unit in X.UNITS:
            s = X.spec(unit)
            G = lambda ob=None, sy=None, orig=ORIG, img=IMG, t=None: X.gate_ok(X.gates(ob or fake_ob(unit, syms=sy), sy or fake_syms(unit), unit, orig, img,
                                                                                      t or tg()))
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg())
            self.assertTrue(X.gate_ok(g), (unit, g))
            self.assertEqual((g['commons'], g['undefined']), ([('_hostid', 4)], ['_fpu_exists', '_kalloc']))
            self.assertTrue(G(sy=fake_syms(unit, local_data=False)))
            self.assertFalse(G(t=tg(False)))                                                       # targets_inside
            self.assertFalse(G(ob=fake_ob(unit, text=TEXT[unit] - 4)))
            self.assertFalse(G(ob=fake_ob(unit, talign=bad_align(s['funcs'][0][1]))))
            self.assertFalse(G(ob=fake_ob(unit, dalign=bad_align(s['data']['addr']))))
            self.assertFalse(G(ob=fake_ob(unit, dsize=s['data']['size'][1] + 8)))
            self.assertFalse(G(ob=fake_ob(unit, dsize=s['data']['size'][0] - 1)))
            self.assertTrue(G(ob=fake_ob(unit, dsize=s['data']['size'][0])))
            self.assertFalse(G(ob=fake_ob(unit, dflags=1)))                                        # zero-fill, not __data
            self.assertFalse(G(ob=fake_ob(unit, nodata=True)))
            self.assertFalse(G(ob=fake_ob(unit, extra=dict(index=3, segname='__DATA', sectname='__bss', size=4, flags=1, align=2,
                                                          nreloc=0, relocs=[]))))                  # never __bss
            self.assertFalse(G(ob=fake_ob(unit, extra=dict(index=3, segname='__TEXT', sectname='__const', size=4, flags=0, align=2,
                                                          nreloc=0, relocs=[]))))                  # never __const
            if s['data']['relocs']:
                r = s['data']['relocs']
                self.assertFalse(G(ob=fake_ob(unit, drelocs=[drel(o) for o in r[1:]])))           # one missing
                self.assertFalse(G(ob=fake_ob(unit, drelocs=[drel(o) for o in r] + [drel(0)])))   # one extra
            else:
                self.assertFalse(G(ob=fake_ob(unit, drelocs=[drel(0)])))
            ss = fake_syms(unit, static_ext=True)
            if s['local_text']:
                self.assertFalse(G(ob=fake_ob(unit, syms=ss), sy=ss))                              # the static made external
            d0 = s['data']['defs'][0]
            self.assertFalse(G(sy=[x for x in fake_syms(unit) if x[0] != d0[0]]))                 # an external data definition missing
            self.assertFalse(G(sy=[x for x in fake_syms(unit) if x[0] != d0[0]] + [(d0[0], 'SECT', '__data', True, d0[2] + 4)]))
            self.assertFalse(G(sy=[x for x in fake_syms(unit) if x[0] != d0[0]] + [(d0[0], 'SECT', '__data', False, d0[2])]))
            self.assertFalse(G(sy=fake_syms(unit) + [('_extra', 'SECT', '__data', True, 0)]))      # an external not in the original
            self.assertFalse(G(sy=fake_syms(unit) + [('_l', 'SECT', '__data', False, DLEN[unit])]))   # local outside
            self.assertFalse(G(img=IMG | {'_devtab'}) if 'F' in s['bodies'] else G(sy=fake_syms(unit) + [('_stab_only', 'SECT', '__data', False, 0)]))
            self.assertFalse(G(sy=fake_syms(unit) + [('_x', 'COMMON', None, True, 4)]))           # COMMON, not an original name
            self.assertFalse(G(sy=fake_syms(unit) + [('_y', 'UNDF', None, True, 0)]))             # undefined, not an original name
            self.assertFalse(G(sy=fake_syms(unit) + [('_utimersp', 'UNDF', None, True, 4)]))      # undefined with a value
            self.assertFalse(G(sy=fake_syms(unit) + [('_utimersp', 'UNDF', None, False, 0)]))     # not external
            self.assertTrue(G(sy=fake_syms(unit) + [('_utimersp', 'COMMON', None, True, 8), ('_active_threads', 'UNDF', None, True, 0)]))
            self.assertFalse(G(sy=fake_syms(unit) + [('_d', 'SECT', '__bss', False, 0)]))
            self.assertFalse(G(sy=fake_syms(unit) + [fake_syms(unit)[1]]))                         # duplicate name
        self.assertFalse(X.gate_ok(X.gates(fake_ob('fsysmemfpu', syms=fake_syms('fsysmem')), fake_syms('fsysmem'), 'fsysmemfpu', ORIG, IMG, tg())))
        self.assertEqual([bad_align(a) for a in (0xf0098140, 0xf0098ab0, 0xf0112910, 0xf0113478)], [7, 5, 5, 4])

    def test_no_extern_to_local(self):
        unit = 'fsysmem'
        ob = fake_ob(unit)
        lidx = [i for i, y in enumerate(ob['symbols']) if y['kind'] == 'SECT' and not y['ext']]
        ob['sections'][0]['relocs'].append(dict(scattered=False, address=12, symbolnum=lidx[0], pcrel=1, length=2, extern=1, type=6))
        self.assertFalse(X.gate_ok(X.gates(ob, fake_syms(unit), unit, ORIG, IMG, tg())))

    def _orig(self, unit):
        """an original-like interval: strings at the unit's string offsets, pointer words at its relocations, zero elsewhere."""
        s = X.spec(unit)['data']
        b = bytearray(s['orig'])
        for k in s['strings']:
            b[k:k + 2] = b'ab'
        for o in s['relocs']:
            b[o:o + 4] = b'\xf0\x11\x29\x10'
        return bytes(b)

    def test_data_check(self):
        l1 = lambda n: dict(byte_differences=0, references=n, refs_differ=0, refs_unverified=0)
        for unit in X.UNITS:
            s = X.spec(unit)['data']
            o = self._orig(unit)
            R = [drel(x) for x in s['relocs']]
            db = bytearray(o)
            for x in s['relocs']:
                db[x:x + 4] = b'\0\0\0\x10'                                                       # unrelocated field values differ
            db = bytes(db)
            self.assertTrue(X.data_check(unit, db, R, o, l1(len(R)))['ok'], unit)
            short = db[:s['size'][0]]
            self.assertEqual(X.data_check(unit, short, R, o, l1(len(R)))['ok'], s['size'][0] == s['orig'] or o[s['size'][0]:] == bytes(s['orig'] - s['size'][0]))
            self.assertFalse(X.data_check(unit, db[:s['size'][0] - 1], R, o, l1(len(R)))['ok'])
            self.assertFalse(X.data_check(unit, db + bytes(8), R, o, l1(len(R)))['ok'])
            b = bytearray(db); b[s['strings'][0]] ^= 1
            self.assertFalse(X.data_check(unit, bytes(b), R, o, l1(len(R)))['ok'])                # a byte outside the relocations
            self.assertFalse(X.data_check(unit, db, R, o, None)['ok'])
            self.assertFalse(X.data_check(unit, db, R, o, dict(l1(len(R)), refs_differ=1))['ok'])
            self.assertFalse(X.data_check(unit, db, R, o, dict(l1(len(R)), refs_unverified=1))['ok'])
            self.assertFalse(X.data_check(unit, db, R, o, dict(l1(len(R)), byte_differences=1))['ok'])
            self.assertFalse(X.data_check(unit, db, R, o, l1(len(R) + 1))['ok'])
            self.assertFalse(X.data_check(unit, db, R, o[:-8], l1(len(R)))['ok'])                 # the original interval length
            self.assertFalse(X.data_check(unit, None, [], o, None)['ok'])
            if R:
                self.assertFalse(X.data_check(unit, db, R[1:], o, l1(len(R) - 1))['ok'])
                self.assertFalse(X.data_check(unit, db, [dict(R[0], length=1)] + R[1:], o, l1(len(R)))['ok'])
                self.assertFalse(X.data_check(unit, db, [dict(R[0], pcrel=1)] + R[1:], o, l1(len(R)))['ok'])
                self.assertFalse(X.data_check(unit, db, [dict(R[0], type=1)] + R[1:], o, l1(len(R)))['ok'])
            else:
                self.assertFalse(X.data_check(unit, db, [drel(0)], o, l1(1))['ok'])
        o = self._orig('fpu')
        o2 = o[:-5] + b'\1' + o[-4:]                                                               # a non-zero byte in the uncovered tail
        self.assertFalse(X.data_check('fpu', o2[:107], [], o2, l1(0))['ok'])
        self.assertTrue(X.data_check('fpu', o[:107], [], o, l1(0))['ok'])

    def test_string_starts(self):
        d = b'@(#)x\0\0\0name\0\0\0\0' + b'\xf0\x11\x2a\x5c' + b'parity\0\0' + b'\0\0\0\x20\0\0\0\0' + b'mid\0'
        self.assertEqual(X.string_starts(d, [16]), [0, 8, 20, 36])                                   # after a pointer word; ' ' (one char) is no string
        self.assertEqual(X.string_starts(d, []), [0, 8, 36])                                          # without the pointer: 0x2a follows 0x11, no start
        self.assertEqual(X.string_starts(b'ab', []), [])                                              # no NUL

    def _functions(self, unit):
        s = X.spec(unit)
        a0 = s['funcs'][0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + z], image_range=[a, a + z], verdict='MATCH', bytes=0,
                     refs_differ=0, refs_unverified=0, data_sections={}) for n, a, z in s['funcs']]

    def test_judge(self):
        for unit in X.UNITS:
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg())
            P = X.want_places(unit)
            ok = dict(verdict='OBJECT_MATCH', reasons=[])
            J = lambda **k: X.judge(unit, k.get('run', True), k.get('dep', True), k.get('comp', True), k.get('g', g), k.get('l1', ok), k.get('pl', P),
                                    k.get('f', self._functions(unit)), k.get('glob', True), k.get('data', True), k.get('err', True))['status']
            self.assertEqual(J(), 'supported')
            self.assertEqual(J(run=False), 'invalid')
            self.assertEqual(J(glob=False), 'invalid')
            self.assertEqual(J(dep=False), 'preprocess failed')
            self.assertEqual(J(comp=False), 'compile failed')
            self.assertEqual(J(g=dict(g, sections_ok=False)), 'gate')
            self.assertEqual(J(data=False), 'not supported')
            self.assertEqual(J(err=False), 'not supported')
            self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=['x'])), 'not supported')
            self.assertEqual(J(l1=dict(verdict='OBJECT_MATCH', reasons=['x'])), 'not supported')
            self.assertEqual(J(pl=dict(P, **{'__DATA,__data': hex(0xf0112918)})), 'not supported')
            f = self._functions(unit); f[0] = dict(f[0], verdict='NOT_MATCH', bytes=4)
            self.assertEqual(J(f=f), 'not supported')
            f = self._functions(unit); f[1] = dict(f[1], refs_unverified=1)
            self.assertEqual(J(f=f), 'not supported')
            f = self._functions(unit)[:-1]
            self.assertEqual(J(f=f), 'not supported')
        self.assertEqual(X.forms_of({'fsysmem': 'supported', 'fpu': 'supported', 'fsysmemfpu': 'not supported'}),
                         {'FM_P': True, 'S1': False})
        self.assertEqual(X.forms_of({'fsysmem': 'supported', 'fpu': 'gate', 'fsysmemfpu': 'supported'}), {'FM_P': False, 'S1': True})

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        d = O.img.read(X.D0, X.D1 - X.D0)
        self.assertEqual(d[0x2e0a - 0x2910 + 0:0x2e0a - 0x2910 + 2], b'\0\x04')                     # the eccmemctl flags memerr reads
        self.assertEqual(int.from_bytes(O.img.read(0xf0098a4c, 4), 'big'), 0xc410a20a)              # lduh [%g2+522] (0xf0112c00 + 522)
        self.assertEqual(0xf0112c00 + 522 - 0xf0112df4, 22)

    def test_vid(self):
        self.assertEqual((X.vid('01'), X.vid('15')), ('p01', 'p15'))
        for bad in ('00', '16', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)


if __name__ == '__main__':
    unittest.main()
