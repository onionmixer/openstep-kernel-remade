#!/usr/bin/env python3
"""test_m4_sparc_spt.py -- plan 1029: tests of m4_sparc_spt.py (pure parts and the original facts; expectations rebuilt here, negative
cases; after test_m4_sparc_srm.py: no jump table, no __bss, units without data, the three unnamed tables, the unit with its own head)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_spt as X
import m3_sparc_wide as W
import sparc_reloc as R

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SC = dict({n: 8 for n in ('_kernel_region', '_kernel_seg_end', '_kernel_seg_entries', '_kernel_seg_entries_end', '_kernel_seg_pools',
                          '_kernel_seg_tables', '_kernel_seg_tables_end', '_kernel_seg_tables_phys', '_lru_context')},
          _kernel_pmap_store=40, _kernel_reg_entry=88)
ORIG = {'_printf', '_panic', '_hz', '_master_cpu'} | set(SC)
TEXT = {'pmap_srmmu': 7672, 'lock_text': 92, 'pmap_srmmu_lock': 7764, 'simple_lock': 92}
WITH = ('pmap_srmmu', 'pmap_srmmu_lock')                # the units with data
OWN = {u: SC if u in WITH else {} for u in TEXT}
LOCALS = [28, 60, 128]
TABLES = {28: [-1, 0, 1, 1, 4, 2, 3, 3], 60: [-1, 6, 7, 7, 6, 6, 7, 7], 128: [1, 3, 5, 7, 4, 1, 5, 7]}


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
    """a made-up original text: one image sethi at 0, one hardware sethi at 4, one call out of the unit at 8, one call inside at 12."""
    n = TEXT[unit] // 4
    w = [0x01000000] * n
    w[0] = 0x113c0466
    w[1] = 0x113fbfa8
    w[2] = 0x40000000 | n
    w[3] = 0x40000002
    return b''.join(x.to_bytes(4, 'big') for x in w)


def rel(o, t, **k):
    return dict(dict(scattered=False, address=o, symbolnum=0, pcrel=0, length=2, extern=1, type=t), **k)


def van(o, **k):
    return dict(dict(scattered=False, address=o, symbolnum=2, pcrel=0, length=2, extern=0, type=0), **k)


def text_relocs(hiat=(0,), callat=(8,)):
    out = []
    for o in hiat:
        out += [rel(o, NUM['HI22']), rel(0, NUM['PAIR'])]
    return out + [rel(o, NUM['WDISP30'], pcrel=1) for o in callat]


def fake_syms(unit, dloc=None, com=None):
    s = X.spec(unit)
    a0 = s['funcs'][0][1]
    o = [(n, 'SECT', '__text', True, a - a0) for n, a, z in s['funcs']]
    if unit in WITH:
        o += [(n, 'SECT', '__data', True, p) for n, e, p in s['data']['defs']]
        o += [('_ld%d' % p, 'SECT', '__data', False, p) for p in (LOCALS if dloc is None else dloc)]
    o += [(n, 'COMMON', None, True, z) for n, z in (OWN[unit] if com is None else com).items()]
    return o + [('_printf', 'UNDF', None, True, 0), ('_panic', 'UNDF', None, True, 0), ('_master_cpu', 'COMMON', None, True, 8)]


def fake_ob(unit, syms=None, text=None, talign=2, dalign=3, dsize=1260, dflags=0, drel=(), trel=None, more=(), drop=()):
    S = [dict(segname='__TEXT', sectname='__text', size=TEXT[unit] if text is None else text, flags=0, align=talign,
              relocs=text_relocs() if trel is None else trel)]
    if unit in WITH:
        S.append(dict(segname='__DATA', sectname='__data', size=dsize, flags=dflags, align=dalign, relocs=list(drel)))
    S = [x for x in S if x['sectname'] not in drop] + [dict(m) for m in more]
    for i, x in enumerate(S):
        x.update(index=i + 1, addr=0, nreloc=len(x['relocs']))
    return dict(filetype=1, cputype=14, endian='big', sections=S,
                symbols=[dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(unit))])


def G(unit, sy=None, t=True, img=ORIG, ob=None, **k):
    sy = sy or fake_syms(unit)
    return X.gate_ok(X.gates(ob or fake_ob(unit, syms=sy, **k), sy, unit, ORIG, img, [('__TEXT,__text', 8, 0, '__TEXT,__text', 0, t)], words(unit)))


SEC = lambda seg, sect, size=4, flags=0: dict(segname=seg, sectname=sect, size=size, flags=flags, align=2, relocs=[])


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual({u: sum(z for n, a, z in X.spec(u)['funcs']) for u in X.UNITS}, TEXT)
        self.assertEqual({u: X.own_commons(u) for u in X.UNITS}, OWN)
        self.assertEqual({u: X.spec(u)['data'] is not None for u in X.UNITS}, {u: u in WITH for u in TEXT})
        for u in WITH:
            d = X.spec(u)['data']
            self.assertEqual((d['addr'], d['orig'], d['size'], d['locals'], d['relocs'], len(d['strings']), d['ends']),
                             (0xf0118d78, 1264, (1260, 1264), LOCALS, [], 28, [o + 32 for o in LOCALS]))
        f = [x for b in X.BODY.values() for x in b['funcs']]
        self.assertEqual((f[0][1], f[-1][1] + f[-1][2], sum(x[2] for x in f), len(f)), (X.T0, X.T1, 7764, 24))
        self.assertEqual(dict(X.S_TABLES), TABLES)
        self.assertTrue(all([b for u in us for b in X.UNITS[u][1]] == list(X.BODY) for us in X.FORMS.values()))
        self.assertEqual(X.want_places('pmap_srmmu_lock'), {'__TEXT,__text': '0xf00a14a8', '__DATA,__data': '0xf0118d78'})
        self.assertEqual(X.want_places('lock_text'), {'__TEXT,__text': '0xf00a32a0'})
        self.assertEqual(X.OK_STATUS, ('supported',))

    def test_compose(self):
        h = '/* h */\n' + X.MARK
        self.assertEqual(X.compose(h, ['a\n', 'b\n']), h + 'a\nb\n')
        for bad in (('/* h */\n', ['a\n']), (h + 'x\n', ['a\n']), (h, ['a\n' + X.MARK]), (h, ['a\r\n'])):
            with self.assertRaises(AssertionError):
                X.compose(*bad)
        self.assertEqual(X.own_text('/* x */\nint a;\n'), '/* x */\nint a;\n')
        for bad in ('int a;\n', '/* x */\r\n', '/* x */', '/* x */\n' + X.MARK):
            with self.assertRaises(AssertionError):
                X.own_text(bad)

    def test_lines(self):
        with open(W.G1X_CMD) as f:
            g = f.read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual((len(runs), len(exps)), (8, 4))
        for j, u in enumerate(X.UNITS):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[-1]), ('sparc', '-O2', 'stage/P1029p01__%s__%s.o' % (X.UNITS[u][0], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % u]))
            self.assertEqual(exps[j], 'EXPECT P1029p01__%s__%s.o' % (X.UNITS[u][0], u))
        for bad in ('00', '21', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)

    def test_gates_sections(self):
        for u in X.UNITS:
            self.assertTrue(G(u), u)
            self.assertFalse(G(u, t=False))
            for k in (dict(text=TEXT[u] - 4), dict(talign=8), dict(more=[SEC('__TEXT', '__const')]), dict(more=[SEC('__DATA', '__bss', flags=1)])):
                self.assertFalse(G(u, **k), (u, k))
        for u in WITH:
            self.assertTrue(G(u, dsize=1264))
            for k in (dict(dsize=1259), dict(dsize=1265), dict(dflags=1), dict(drop=('__data',)), dict(drel=[van(36)]), dict(dalign=12)):
                self.assertFalse(G(u, **k), (u, k))
        for u in set(TEXT) - set(WITH):                                      # a unit without data has no __data section at all
            self.assertFalse(G(u, more=[SEC('__DATA', '__data')]))
            self.assertFalse(G(u, more=[SEC('__DATA', '__data', size=0)]))

    def test_gates_symbols(self):
        for u in X.UNITS:
            s = fake_syms(u)
            for bad in (('_hz', 'COMMON', None, True, 8), ('_nope', 'UNDF', None, True, 0), ('_hz', 'UNDF', None, True, 4), ('_hz', 'UNDF', None, False, 0),
                        s[0], ('_lbss', 'SECT', '__bss', False, 0), ('_st', 'SECT', '__text', False, 4)):
                self.assertFalse(G(u, sy=s + [bad]), (u, bad))
            self.assertTrue(G(u, sy=s + [('_hz', 'UNDF', None, True, 0)]))
            self.assertFalse(G(u, sy=[x if x != s[1] else x[:3] + (False,) + x[4:] for x in s]), u)                # a static function
        for u in WITH:
            s = fake_syms(u)
            self.assertFalse(G(u, sy=fake_syms(u, dloc=LOCALS + [96])))
            self.assertTrue(G(u, sy=fake_syms(u, dloc=[])))
            d = [x for x in s if x[2] == '__data' and x[3]]
            o = [x for x in s if x != d[0]]
            self.assertFalse(G(u, sy=o))
            self.assertFalse(G(u, sy=o + [(d[0][0], 'SECT', '__data', True, d[0][4] + 4)]))

    def test_own_commons(self):
        for u in WITH:
            for n, z in SC.items():
                less = {k: v for k, v in SC.items() if k != n}
                self.assertFalse(G(u, sy=fake_syms(u, com=less)), (u, n))                                          # missing
                self.assertFalse(G(u, sy=fake_syms(u, com=dict(less, **{n: z + 8}))), (u, n))                      # wrong size
                self.assertFalse(G(u, sy=fake_syms(u, com=less) + [(n, 'UNDF', None, True, 0)]), (u, n))           # only declared
        self.assertFalse(G('lock_text', sy=fake_syms('lock_text', com={'_lru_context': 8})))

    def test_text_refs(self):
        for u in X.UNITS:
            for tr in (text_relocs(hiat=()), text_relocs(callat=()), text_relocs(hiat=(0, 0)), text_relocs(callat=(8, 8)), text_relocs() + [van(16)],
                       text_relocs() + [van(0)], text_relocs(hiat=(4,))):
                self.assertFalse(G(u, trel=tr), u)
            self.assertTrue(G(u, trel=text_relocs(callat=(8, 12))))
            self.assertTrue(G(u, trel=text_relocs(hiat=(0, 20))))

    def test_string_starts(self):
        d = b'\0\0\0\0' + b'\0\0\0\x07' + b'ab\0\0' + b'cd\0\0'
        self.assertEqual(X.string_starts(d, []), [12])
        self.assertEqual(X.string_starts(d, [], [8]), [8, 12])
        self.assertEqual(X.string_starts(d, [4], []), [8, 12])

    def test_data_check(self):
        l1 = lambda **k: dict(dict(byte_differences=0, references=0, refs_differ=0, refs_unverified=0), **k)
        import m5_sparc_probe as P
        o = P.OrigImg('sparc').img.read(0xf0118d78, 1264)                    # the original bytes themselves
        for u in WITH:
            D = lambda b=o[:1260], r=(), g=o, l=l1(): X.data_check(u, b, list(r), g, l)['ok']
            self.assertTrue(D(), u)
            self.assertTrue(D(b=o))
            t = bytearray(o[:1260])
            t[60 + 31] ^= 1                                                  # the last cell of the second table
            g = bytearray(o)
            g[191] = 1                                                       # a string after a byte that is neither zero nor a table end
            for k in (dict(b=bytes(t)), dict(b=o[:1259]), dict(b=o + bytes(8)), dict(b=None), dict(l=None), dict(l=l1(refs_differ=1)), dict(l=l1(byte_differences=1)),
                      dict(l=l1(references=1)), dict(g=o[:-8]), dict(r=[van(4)]), dict(b=bytes(g[:1260]), g=bytes(g))):
                self.assertFalse(D(**k), (u, list(k)))
        for u in set(TEXT) - set(WITH):
            self.assertTrue(X.data_check(u, None, [], None, None)['ok'])
            self.assertFalse(X.data_check(u, b'', [], None, None)['ok'])
            self.assertFalse(X.data_check(u, b'\0' * 4, [], None, None)['ok'])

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
            for k in (dict(d=False), dict(err=False), dict(l1=dict(verdict='NOT_MATCH', reasons=['x'])), dict(l1=dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified'])),
                      dict(f=F[:-1]), dict(f=[dict(F[0], bytes=4)] + F[1:]), dict(f=[dict(F[0], refs_differ=1)] + F[1:]), dict(f=[dict(F[0], verdict='MATCH_UNVERIFIED')] + F[1:]),
                      dict(pl={'__TEXT,__text': '0xf00a14ac'})):
                self.assertEqual(J(**k), 'not supported', (u, list(k)))
        st = {u: 'supported' for u in X.UNITS}
        self.assertEqual(dict(X.forms_of(st)), {'F2': True, 'F2t': True, 'J': True})
        st.update(lock_text='text and data supported, bss unverified')
        self.assertEqual(dict(X.forms_of(st)), {'F2': True, 'F2t': False, 'J': True})

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        t = O.img.read(X.T0, 7764)                                           # the original itself: an object without relocations must fail
        ok, prob = X.text_refs_check(dict(sections=[dict(segname='__TEXT', sectname='__text', relocs=[])]), 'pmap_srmmu_lock', t)
        self.assertFalse(ok)
        self.assertTrue(any(p[1] == 'sethi' for p in prob) and any(p[1] == 'call' for p in prob))
        keep = X.S_TABLES[0][1][3]
        X.S_TABLES[0][1][3] = 9                                              # a wrong table value is seen
        try:
            self.assertFalse(X.original_ok(O))
        finally:
            X.S_TABLES[0][1][3] = keep


if __name__ == '__main__':
    unittest.main()
