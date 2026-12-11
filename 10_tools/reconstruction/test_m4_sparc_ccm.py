#!/usr/bin/env python3
"""test_m4_sparc_ccm.py -- plan 1002: tests of m4_sparc_ccm.py (pure parts and the original facts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ccm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMG = {'_tick', '_splusclock', '_spl6', '_active_threads', '_etext', '_stab_only'}
ORIG = {'_tick', '_splusclock', '_spl6', '_active_threads', '_etext'}
SIZES = {'machine_clock': 1432, 'fault_copy': 1124, 'clockcopy': 2556}
CONST_DEFS = [('_clock_attrs', 'SECT', '__const', False, 0), ('_timer_attrs', 'SECT', '__const', False, 32)]
BSS_DEFS = [('_system_time', 'SECT', '__bss', False, 0), ('_timer_expire', 'SECT', '__bss', False, 40)]


def fake_syms(unit, static_ext=False):
    s = X.spec(unit)
    a0 = s['funcs'][0][1]
    out = [(n, 'SECT', '__text', (n not in s['local_text']) or static_ext, a - a0) for n, a, z in s['funcs']]
    if s['const']:
        out += CONST_DEFS
    if s['bss']:
        out += BSS_DEFS
    return out + [('_tick', 'UNDF', None, True, 0), ('_spl6', 'UNDF', None, True, 0), ('_active_threads', 'COMMON', None, True, 4)]


def fake_ob(unit, text=None, talign=2, calign=3, balign=3, const=None, bss=None, extra=None, syms=None, crelocs=None, noconst=False, bssflags=1):
    s = X.spec(unit)
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else SIZES[unit], flags=0,
                 align=talign, nreloc=1, relocs=[dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=6)])]
    if s['const'] and not noconst:
        cr = crelocs or []
        secs.append(dict(index=2, segname='__TEXT', sectname='__const', size=const if const is not None else 48, flags=0, align=calign,
                         nreloc=len(cr), relocs=cr))
    if s['bss']:
        secs.append(dict(index=3, segname='__DATA', sectname='__bss', size=bss if bss is not None else 48, flags=bssflags, align=balign,
                         nreloc=0, relocs=[]))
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
    return [('__TEXT,__text', 8, 0, '__DATA,__bss', 4, ok)]


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual({u: sum(z for n, a, z in X.spec(u)['funcs']) for u in X.UNITS}, SIZES)
        self.assertEqual([len(b['funcs']) for b in X.BODY.values()], [15, 9])
        allf = [f for b in X.BODY.values() for f in b['funcs']]
        self.assertTrue(all(allf[k][1] + allf[k][2] == allf[k + 1][1] for k in range(len(allf) - 1)))
        self.assertEqual((allf[0][1], allf[-1][1] + allf[-1][2]), (X.T0, X.T1))
        self.assertEqual([a for n, a, z in allf if n == X.UNNAMED], [0xf0097ab4])
        self.assertEqual(allf[15][1], 0xf0097cdc)
        c = X.spec('machine_clock')
        self.assertEqual((c['const'], c['bss']['addr'], c['bss']['size'], len(c['bss']['users'])), (True, 0xf0131468, 48, 10))
        self.assertEqual(sorted(set(n for n, a, z in c['funcs']) - set(c['bss']['users'])),
                         sorted(['_statclock_init', '_us_spin', '_us_spin_calibrate', '_clock_attributes', '_timer_attributes']))
        f = X.spec('fault_copy')
        self.assertEqual((f['const'], f['bss'], f['local_text']), (False, None, []))
        j = X.spec('clockcopy')
        self.assertEqual((j['const'], j['bss'], j['local_text']), (True, c['bss'], [X.UNNAMED]))
        self.assertEqual(bytes.fromhex(X.CONST_HEX)[8:16], (10000000).to_bytes(8, 'big'))
        self.assertEqual(bytes.fromhex(X.CONST_HEX)[24:32], (1000000000).to_bytes(8, 'big'))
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
        self.assertEqual((len(runs), len(exps)), (6, 3))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                             ('sparc', '-O2', 'src/src/machdep/sparc/%s.c' % u, 'stage/P1002p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % u]))
        self.assertEqual(exps, ['EXPECT P1002p01__C__machine_clock.o', 'EXPECT P1002p01__F__fault_copy.o', 'EXPECT P1002p01__CF__clockcopy.o'])
        for bad in ('00', '13', '1'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_gates(self):
        for unit in X.UNITS:
            s = X.spec(unit)
            G = lambda ob=None, sy=None, orig=ORIG, img=IMG, t=None: X.gate_ok(X.gates(ob or fake_ob(unit, syms=sy), sy or fake_syms(unit), unit, orig, img,
                                                                                      t or tg()))
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg())
            self.assertTrue(X.gate_ok(g), (unit, g))
            self.assertEqual((g['commons'], g['undefined']), ([('_active_threads', 4)], ['_spl6', '_tick']))
            self.assertFalse(G(t=tg(False)))                                                       # targets_inside
            self.assertFalse(G(ob=fake_ob(unit, text=SIZES[unit] - 4)))
            self.assertFalse(G(ob=fake_ob(unit, talign=bad_align(s['funcs'][0][1]))))
            ss = fake_syms(unit, static_ext=True)
            if s['local_text']:
                self.assertFalse(G(ob=fake_ob(unit, syms=ss), sy=ss))                              # the static made external
            self.assertFalse(G(sy=fake_syms(unit) + [('_x', 'COMMON', None, True, 4)]))           # COMMON, not an original name
            self.assertFalse(G(sy=fake_syms(unit) + [('_y', 'UNDF', None, True, 0)]))             # undefined, not an original name
            self.assertFalse(G(sy=fake_syms(unit) + [('_etext', 'UNDF', None, True, 4)]))         # undefined with a value
            self.assertFalse(G(sy=fake_syms(unit) + [('_etext', 'UNDF', None, False, 0)]))        # not external
            self.assertTrue(G(sy=fake_syms(unit) + [('_etext', 'COMMON', None, True, 4), ('_splusclock', 'UNDF', None, True, 0)]))
            self.assertFalse(G(ob=fake_ob(unit, extra=dict(index=4, segname='__DATA', sectname='__data', size=4, flags=0, align=2,
                                                          nreloc=0, relocs=[]))))                  # never __data
            self.assertFalse(G(sy=fake_syms(unit) + [('_d', 'SECT', '__data', False, 0)]))
            if s['const']:
                self.assertFalse(G(ob=fake_ob(unit, noconst=True)))
                self.assertFalse(G(ob=fake_ob(unit, const=64)))
                self.assertFalse(G(ob=fake_ob(unit, calign=4)))                                    # 0xf00f4fc8 is not 16-B aligned
                self.assertEqual(bad_align(X.CONST[0]), 4)
                self.assertFalse(G(ob=fake_ob(unit, crelocs=[dict(scattered=False, address=0, symbolnum=1, pcrel=0, length=2, extern=0, type=0)])))
                self.assertFalse(G(sy=[x for x in fake_syms(unit) if x[0] != '_timer_attrs'] + [('_timer_attrs', 'SECT', '__const', True, 32)]))
                self.assertFalse(G(sy=[x for x in fake_syms(unit) if x[0] != '_timer_attrs'] + [('_timer_attrs', 'SECT', '__const', False, 48)]))
                self.assertFalse(G(img=IMG | {'_clock_attrs'}))                                     # local = image name
                self.assertEqual(g['const_local_order'], [(0, '_clock_attrs'), (32, '_timer_attrs')])
            else:
                self.assertFalse(G(ob=fake_ob('machine_clock', text=SIZES[unit], syms=fake_syms(unit)), sy=fake_syms(unit)))
                self.assertFalse(G(sy=fake_syms(unit) + [('_c', 'SECT', '__const', False, 0)]))
            if s['bss']:
                self.assertFalse(G(ob=fake_ob(unit, bss=52)))
                self.assertFalse(G(ob=fake_ob(unit, bssflags=0)))
                self.assertFalse(G(ob=fake_ob(unit, balign=bad_align(s['bss']['addr']))))
                self.assertFalse(G(sy=fake_syms(unit) + [('_e', 'SECT', '__bss', True, 4)]))
                self.assertFalse(G(sy=fake_syms(unit) + [('_e', 'SECT', '__bss', False, 48)]))
                self.assertTrue(G(sy=fake_syms(unit) + [('_e', 'SECT', '__bss', False, 8)]))      # order and places recorded only
                self.assertEqual(g['bss_local_order'], [(0, '_system_time'), (40, '_timer_expire')])
            else:
                self.assertFalse(G(sy=fake_syms(unit) + [('_z', 'SECT', '__bss', False, 0)]))
            self.assertFalse(G(sy=fake_syms(unit) + [fake_syms(unit)[1]]))                         # duplicate name
        self.assertFalse(X.gate_ok(X.gates(fake_ob('clockcopy', syms=fake_syms('machine_clock')), fake_syms('machine_clock'), 'clockcopy', ORIG, IMG, tg())))
        self.assertEqual([bad_align(a) for a in (0xf0097744, 0xf0097cdc, 0xf00f4fc8, 0xf0131468)], [3, 3, 4, 4])

    def test_no_extern_to_local(self):
        unit = 'machine_clock'
        ob = fake_ob(unit)
        lidx = [i for i, y in enumerate(ob['symbols']) if y['kind'] == 'SECT' and not y['ext']]
        ob['sections'][0]['relocs'].append(dict(scattered=False, address=12, symbolnum=lidx[0], pcrel=1, length=2, extern=1, type=6))
        self.assertFalse(X.gate_ok(X.gates(ob, fake_syms(unit), unit, ORIG, IMG, tg())))

    def test_const_check(self):
        o = bytes.fromhex(X.CONST_HEX)
        l1 = dict(byte_differences=0, references=0, refs_differ=0, refs_unverified=0)
        for unit in ('machine_clock', 'clockcopy'):
            self.assertTrue(X.const_check(unit, o, [], o, l1)['ok'])
            b = bytearray(o); b[15] ^= 1
            self.assertFalse(X.const_check(unit, bytes(b), [], o, l1)['ok'])
            self.assertFalse(X.const_check(unit, o[:32], [], o, l1)['ok'])
            self.assertFalse(X.const_check(unit, o + bytes(8), [], o, l1)['ok'])
            self.assertFalse(X.const_check(unit, o, [dict(address=0)], o, l1)['ok'])
            self.assertFalse(X.const_check(unit, o, [], o, None)['ok'])
            self.assertFalse(X.const_check(unit, o, [], o, dict(l1, byte_differences=1))['ok'])
            self.assertFalse(X.const_check(unit, o, [], o, dict(l1, references=1))['ok'])
            self.assertFalse(X.const_check(unit, o, [], bytes(b), l1)['ok'])                       # the original must be the known bytes
            self.assertFalse(X.const_check(unit, None, [], o, l1)['ok'])
        self.assertTrue(X.const_check('fault_copy', None, [], o, None)['ok'])
        self.assertFalse(X.const_check('fault_copy', o, [], o, l1)['ok'])

    def _functions(self, unit, bss=False, const_split=(0, 32, 48)):
        s = X.spec(unit)
        a0 = s['funcs'][0][1]
        users = s['bss']['users'] if s['bss'] else []
        f = []
        for n, a, z in s['funcs']:
            ds = {}
            if n in users:
                ds['__DATA,__bss'] = 'unverified' if bss else 'ok'
            if n in ('_clock_attributes', '_timer_attributes'):
                ds['__TEXT,__const'] = 'ok'
            f.append(dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + z], image_range=[a, a + z],
                          verdict='MATCH_UNVERIFIED' if bss and n in users else 'MATCH', bytes=0, refs_differ=0, refs_unverified=0,
                          data_sections=ds))
        if s['const']:
            for k in range(len(const_split) - 1):
                b, e = const_split[k], const_split[k + 1]
                f.append(dict(names=['_c%d' % k], section='__TEXT,__const', range=[b, e], image_range=[X.CONST[0] + b, X.CONST[0] + e],
                              verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0, data_sections={}))
        return f

    def test_judge(self):
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        nm = dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified'])
        J = lambda unit, g, l1, pl, f, gl=True, co=True, se=True, nb=0: X.judge(unit, True, True, True, g, l1, pl, f, gl, co, se, nb)
        for unit in X.UNITS:
            s = X.spec(unit)
            nb = len(s['bss']['users']) if s['bss'] else 0
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg())
            f = self._functions(unit)
            fb = self._functions(unit, bss=True)
            pl = X.want_places(unit)
            self.assertEqual(sorted(pl), sorted(['__TEXT,__text'] + (['__TEXT,__const'] if s['const'] else []) + (['__DATA,__bss'] if s['bss'] else [])))
            self.assertTrue(J(unit, g, ok, pl, f, nb=nb)['supported'])
            r = J(unit, g, nm, pl, fb, nb=nb)
            if s['bss']:
                self.assertEqual((r['status'], r['supported'], r['text_const_supported']), (X.STATUS_BSS, False, True))
                self.assertTrue(J(unit, g, nm, pl, self._functions(unit, bss=True, const_split=(0, 48)), nb=nb)['text_const_supported'])
                self.assertTrue(J(unit, g, nm, pl, self._functions(unit, bss=True, const_split=(0, 16, 32, 48)), nb=nb)['text_const_supported'])
                self.assertFalse(J(unit, g, nm, pl, self._functions(unit, bss=True, const_split=(0, 40)), nb=nb)['text_const_supported'])
                self.assertFalse(J(unit, g, nm, pl, self._functions(unit, bss=True, const_split=(8, 48)), nb=nb)['text_const_supported'])
                self.assertFalse(J(unit, g, nm, pl, fb, se=False, nb=nb)['text_const_supported'])
                self.assertFalse(J(unit, g, nm, pl, fb, nb=nb - 1)['text_const_supported'])
                self.assertFalse(J(unit, g, nm, pl, fb, co=False, nb=nb)['text_const_supported'])
                self.assertFalse(J(unit, g, dict(nm, reasons=nm['reasons'] + ['x']), pl, fb, nb=nb)['text_const_supported'])
                other = [k for k, (n, a, z) in enumerate(s['funcs']) if n not in s['bss']['users']]
                f4 = copy.deepcopy(fb); f4[other[0]]['data_sections']['__DATA,__bss'] = 'unverified'; f4[other[0]]['verdict'] = 'MATCH_UNVERIFIED'
                self.assertFalse(J(unit, g, nm, pl, f4, nb=nb + 1)['text_const_supported'])
                f5 = copy.deepcopy(fb); u0 = [k for k, (n, a, z) in enumerate(s['funcs']) if n in s['bss']['users']][0]
                f5[u0]['verdict'] = 'MATCH'; f5[u0]['data_sections'] = {}
                self.assertFalse(J(unit, g, nm, pl, f5, nb=nb)['text_const_supported'])             # a bss user missing
                f6 = copy.deepcopy(fb); f6[-1]['verdict'] = 'MATCH_UNVERIFIED'; f6[-1]['data_sections'] = {'__DATA,__bss': 'unverified'}
                self.assertFalse(J(unit, g, nm, pl, f6, nb=nb)['text_const_supported'])             # a const entry unverified
                f7 = copy.deepcopy(fb); f7[-1]['bytes'] = 1
                self.assertFalse(J(unit, g, nm, pl, f7, nb=nb)['text_const_supported'])
                pl2 = dict(pl); pl2['__DATA,__bss'] = hex(s['bss']['addr'] + 4)
                self.assertFalse(J(unit, g, ok, pl2, f, nb=nb)['supported'])
                pl4 = dict(pl); pl4['__TEXT,__const'] = hex(X.CONST[0] + 8)
                self.assertFalse(J(unit, g, ok, pl4, f, nb=nb)['supported'])
                self.assertFalse(J(unit, g, ok, pl, [x for x in f if x['section'] == '__TEXT,__text'], nb=nb)['supported'])   # no const entry
            else:
                self.assertEqual(r['status'], 'not supported')
                fc = f + [dict(names=['_c'], section='__TEXT,__const', range=[0, 48], image_range=[X.CONST[0], X.CONST[0] + 48], verdict='MATCH',
                               bytes=0, refs_differ=0, refs_unverified=0, data_sections={})]
                self.assertFalse(J(unit, g, ok, pl, fc)['supported'])
            self.assertFalse(J(unit, g, ok, pl, f, se=False, nb=nb)['supported'])
            self.assertFalse(J(unit, g, ok, pl, f, co=False, nb=nb)['supported'])
            self.assertFalse(J(unit, g, dict(ok, reasons=['x']), pl, f, nb=nb)['supported'])
            self.assertEqual(J(unit, g, ok, pl, f, gl=False, nb=nb)['status'], 'invalid')
            self.assertEqual(X.judge(unit, False, True, True, g, ok, pl, f, True, True, True, nb)['status'], 'invalid')
            self.assertEqual(X.judge(unit, True, False, False, g, ok, pl, f, True, True, True, nb)['status'], 'preprocess failed')
            self.assertEqual(X.judge(unit, True, True, False, g, ok, pl, f, True, True, True, nb)['status'], 'compile failed')
            g2 = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg(False))
            self.assertEqual(J(unit, g2, ok, pl, f, nb=nb)['status'], 'gate')
            f2 = copy.deepcopy(f); f2[0]['refs_differ'] = 1
            self.assertFalse(J(unit, g, ok, pl, f2, nb=nb)['supported'])
            f3 = copy.deepcopy(f); f3[0]['names'] = ['_other']
            self.assertFalse(J(unit, g, ok, pl, f3, nb=nb)['supported'])
            self.assertFalse(J(unit, g, ok, pl, f[1:], nb=nb)['supported'])
            pl3 = dict(pl); pl3['__TEXT,__text'] = hex(s['funcs'][0][1] + 4)
            self.assertFalse(J(unit, g, ok, pl3, f, nb=nb)['supported'])
            fx = f + [dict(names=['_x'], section='__DATA,__data', range=[0, 4], image_range=[0, 4], verdict='MATCH', bytes=0, refs_differ=0,
                           refs_unverified=0, data_sections={})]
            self.assertFalse(J(unit, g, ok, pl, fx, nb=nb)['supported'])

    def test_forms(self):
        st = {u: 'supported' for u in X.UNITS}
        self.assertEqual(dict(X.forms_of(st)), dict(K2=True, K1=True))
        st['machine_clock'] = X.STATUS_BSS
        st['clockcopy'] = 'not supported'
        self.assertEqual(dict(X.forms_of(st)), dict(K2=True, K1=False))
        st['fault_copy'] = 'gate'
        self.assertEqual(dict(X.forms_of(st)), dict(K2=False, K1=False))

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        saved = copy.deepcopy(X.BODY)
        try:
            X.BODY['clock']['local_text'] = []                                        # the unnamed static claimed named
            self.assertFalse(X.original_ok(O))
            X.BODY.clear(); X.BODY.update(copy.deepcopy(saved))
            X.BODY['copy']['local_text'] = ['_copystr']                               # a named one claimed unnamed
            self.assertFalse(X.original_ok(O))
            X.BODY.clear(); X.BODY.update(copy.deepcopy(saved))
            f = X.BODY['copy']['funcs']
            X.BODY['copy']['funcs'] = f[:1] + [(f[1][0], f[1][1], f[1][2] + 4)] + [(n, a + 4, z) for n, a, z in f[2:-1]] + [(f[-1][0], f[-1][1] + 4, f[-1][2] - 4)]
            self.assertFalse(X.original_ok(O))                                         # one boundary moved
        finally:
            X.BODY.clear(); X.BODY.update(saved)
        self.assertTrue(X.original_ok(O))
        old = X.CONST_HEX
        try:
            X.CONST_HEX = old[:-2] + '81'
            self.assertFalse(X.original_ok(O))
        finally:
            X.CONST_HEX = old
        oldb = X.BSS
        try:
            X.BSS = (0xf00fe000, 48)                                                    # not inside the zero-fill __bss
            self.assertFalse(X.original_ok(O))
        finally:
            X.BSS = oldb
        self.assertTrue(X.original_ok(O))

    def test_base(self):
        self.assertEqual(X.base_sha(), X.BASE_SHA)
        self.assertEqual(len(X.base_check()), 926)


if __name__ == '__main__':
    unittest.main(verbosity=2)
