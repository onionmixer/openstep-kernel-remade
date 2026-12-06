#!/usr/bin/env python3
"""test_m4_sparc_espm.py -- plan 984: tests of m4_sparc_espm.py (pure parts and the original facts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_espm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DEFINED = {n for n, a, s in X.FUNCS} | {x[0] for x in X.DATA_DEFS} | {'_printf', '_nesp', '_DVMA'}
IMG = DEFINED | {'_abs_only'}
PT = [64, 112, 180, 224, 232, 236, 320, 348, 368, 388, 408, 1420, 1628, 1868, 1932, 2000, 2228] + [3396 + 8 * i for i in range(30)]


def fake_syms(k=4, ext=True):
    a0 = X.FUNCS[0][1]
    s = [(n, 'SECT', '__text', ext, a - a0) for n, a, sz in X.FUNCS[:k]]
    return s + list(X.DATA_DEFS) + [('_printf', 'UNDF', None, True, 0), ('_nesp', 'COMMON', None, True, 4)]


def drel(addrs):
    return [dict(scattered=False, address=a, symbolnum=2, pcrel=0, length=2, extern=0, type=0) for a in addrs]


def fake_ob(k=4, text=None, data=625, drelocs=None, talign=2, dalign=3, extra=None, syms=None):
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else X.size_of(k), flags=0, align=talign,
                 nreloc=1, relocs=[dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=5)]),
            dict(index=2, segname='__DATA', sectname='__data', size=data, flags=0, align=dalign,
                 nreloc=len(drel(X.want_ptrs(data)[0]) if drelocs is None else drelocs), relocs=drel(X.want_ptrs(data)[0]) if drelocs is None else drelocs)]
    if extra:
        secs.append(extra)
    s = [dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(k))]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=s)


def G(ob, syms, targets=(), defined=DEFINED, img=IMG):
    return X.gates(ob, syms, defined, img, list(targets))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_unit(self):
        f = X.FUNCS
        self.assertEqual((len(f), sum(s for n, a, s in f)), (58, 0xf00b805c - 0xf00b374c))
        self.assertTrue(all(f[k][1] + f[k][2] == f[k + 1][1] for k in range(len(f) - 1)))
        self.assertEqual((f[0], f[-1][0]), (('_esp_identify', 0xf00b374c, 84), '_esp_state_name'))
        self.assertEqual(len(set(n for n, a, s in f)), 58)
        self.assertEqual(X.PTRS, PT)
        self.assertEqual(len(X.PTRS), 47)
        self.assertEqual(X.PTR_TEXT, {232: '_esp_identify', 236: '_esp_attach'})
        self.assertEqual(sorted(x[4] for x in X.DATA_DEFS), [0, 4, 8, 12, 16, 64, 112, 180, 224, 228])
        self.assertTrue(all(x[3] for x in X.DATA_DEFS))
        self.assertEqual(X.FINAL_DATA_SIZES, (4022, 4024))
        self.assertEqual((X.DATA, X.ORIG_DATA_LEN), (0xf011e198, 0xf011f150 - 0xf011e198))
        self.assertEqual(X.size_of(4), 84 + 1564 + 260 + 528)
        self.assertEqual(X.want_ptrs(240), ([64, 112, 180, 224, 232, 236], False))
        self.assertEqual(X.want_ptrs(234), ([64, 112, 180, 224], True))
        self.assertEqual(len(X.want_ptrs(4024)[0]), 47)

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual(len(runs), 2)
        c = runs[1].split()
        self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
        self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]), ('sparc', '-O2', 'src/src/bsd/dev/sparc/esp.c', 'stage/P984p01__E__esp.o'))
        self.assertEqual(runs[0], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/bsd/dev/sparc/esp.c']))
        self.assertEqual(exps, ['EXPECT P984p01__E__esp.o'])
        self.assertEqual(X.commands_from(g, '40')[1], ['EXPECT P984p40__E__esp.o'])
        for bad in ('00', '41', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_gates(self):
        g = G(fake_ob(), fake_syms())
        self.assertTrue(X.gate_ok(g), g)
        self.assertEqual((g['k'], g['commons'], g['undefined']), (4, ['_nesp'], ['_printf']))
        for k in (1, 10, 58):
            self.assertTrue(X.gate_ok(G(fake_ob(k=k, data=4024 if k == 58 else 625), fake_syms(k))), k)
        self.assertFalse(X.gate_ok(G(fake_ob(k=0), fake_syms(0))))                                            # no function
        s = [x for x in fake_syms() if x[0] != '_esp_attach']                                                   # not a prefix
        self.assertFalse(X.gate_ok(G(fake_ob(syms=s, text=X.size_of(4) - 1564), s)))
        self.assertFalse(X.gate_ok(G(fake_ob(text=X.size_of(4) + 4), fake_syms())))
        s = fake_syms(4, ext=False)                                                                           # functions local
        self.assertFalse(X.gate_ok(G(fake_ob(syms=s), s)))
        s = fake_syms()[:3] + [('_esp_abort', 'SECT', '__text', True, 1912)] + fake_syms()[4:]                  # misplaced
        self.assertFalse(X.gate_ok(G(fake_ob(syms=s), s)))
        self.assertFalse(X.gate_ok(G(fake_ob(drelocs=drel(PT[:5])), fake_syms())))                               # a pointer word missed
        self.assertFalse(X.gate_ok(G(fake_ob(drelocs=drel(PT[:6] + [240])), fake_syms())))
        self.assertFalse(X.gate_ok(G(fake_ob(data=234), fake_syms())))                                         # a word cut
        self.assertFalse(X.gate_ok(G(fake_ob(extra=dict(index=3, segname='__DATA', sectname='__bss', size=4, flags=1, align=2, nreloc=0,
                                                        relocs=[])), fake_syms())))
        self.assertFalse(X.gate_ok(G(fake_ob(extra=dict(index=3, segname='__TEXT', sectname='__cstring', size=4, flags=2, align=0, nreloc=0,
                                                        relocs=[])), fake_syms())))
        s = [x for x in fake_syms() if x[0] != '_esp_ops']                                                       # a data symbol missing
        self.assertFalse(X.gate_ok(G(fake_ob(syms=s), s)))
        s = [x for x in fake_syms() if x[0] != '_espconf'] + [('_espconf', 'SECT', '__data', False, 4)]         # made static
        self.assertFalse(X.gate_ok(G(fake_ob(syms=s), s)))
        s = fake_syms() + [('_esp_tmp', 'SECT', '__data', False, 300)]                                           # a local data symbol: recorded
        g = G(fake_ob(syms=s), s)
        self.assertTrue(X.gate_ok(g))
        self.assertEqual(g['local_data'], [('_esp_tmp', 300)])
        s = fake_syms() + [('_abs_only', 'SECT', '__data', False, 300)]                                          # local with an image name
        self.assertFalse(X.gate_ok(G(fake_ob(syms=s), s)))
        self.assertFalse(X.gate_ok(G(fake_ob(), fake_syms() + [('_y', 'UNDF', None, True, 0)])))                 # not an original name
        self.assertFalse(X.gate_ok(G(fake_ob(), fake_syms() + [('_x', 'COMMON', None, True, 4)])))
        self.assertTrue(X.gate_ok(G(fake_ob(), fake_syms() + [('_DVMA', 'UNDF', None, True, 0)])))
        self.assertFalse(X.gate_ok(G(fake_ob(), fake_syms(), [('__DATA,__data', 320, 'VANILLA', '__DATA,__data', 0x5000, False)])))
        self.assertTrue(X.gate_ok(G(fake_ob(), fake_syms(), [('__DATA,__data', 320, 'VANILLA', '__DATA,__data', 0x5000, True)])))
        self.assertTrue(X.gate_ok(G(fake_ob(talign=3), fake_syms())) is False)                                   # E0 % 8 = 4
        self.assertTrue(X.gate_ok(G(fake_ob(dalign=3), fake_syms())))                                           # D0 % 8 = 0
        self.assertFalse(X.gate_ok(G(fake_ob(dalign=4), fake_syms())))                                          # D0 % 16 = 8

    def test_no_extern_to_local(self):
        s = fake_syms() + [('_esp_tmp', 'SECT', '__data', False, 300)]
        ob = fake_ob(syms=s)
        lidx = [i for i, y in enumerate(ob['symbols']) if y['kind'] == 'SECT' and not y['ext']]
        ob['sections'][0]['relocs'].append(dict(scattered=False, address=12, symbolnum=lidx[0], pcrel=1, length=2, extern=1, type=5))
        self.assertFalse(X.gate_ok(G(ob, s)))

    def _orig(self):
        import m5_sparc_probe as P
        return P.OrigImg('sparc').img.read(X.DATA, 4024)

    def _masked(self, o, n):
        b = bytearray(o[:n])
        for a in X.want_ptrs(n)[0]:
            b[a:a + 4] = bytes(4)
        return bytes(b)

    def test_data_check(self):
        o = self._orig()
        for n, k in ((625, 4), (280, 1), (4022, 58), (4024, 58), (3000, 57)):
            wp = X.want_ptrs(n)[0]
            l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=len(wp))
            r = X.data_check(self._masked(o, n), drel(wp), o, l1, k)
            self.assertTrue(r['ok'], (n, r))
        l1 = lambda n: dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=len(X.want_ptrs(n)[0]))
        self.assertFalse(X.data_check(self._masked(o, 3000), drel(X.want_ptrs(3000)[0]), o, l1(3000), 58)['ok'])   # K = 58 needs the end
        self.assertFalse(X.data_check(self._masked(o, 4020), drel(X.want_ptrs(4020)[0]), o, l1(4020), 58)['ok'])
        self.assertFalse(X.data_check(self._masked(o, 234), drel(X.want_ptrs(234)[0]), o, l1(234), 1)['ok'])      # word cut
        b = bytearray(self._masked(o, 625)); b[300] ^= 1
        self.assertFalse(X.data_check(bytes(b), drel(X.want_ptrs(625)[0]), o, l1(625), 4)['ok'])
        self.assertFalse(X.data_check(self._masked(o, 625), drel(X.want_ptrs(625)[0][:-1]), o, dict(l1(625), references=10), 4)['ok'])
        self.assertFalse(X.data_check(self._masked(o, 625), drel(X.want_ptrs(625)[0]), o, dict(l1(625), refs_unverified=1), 4)['ok'])
        self.assertFalse(X.data_check(self._masked(o, 625), drel(X.want_ptrs(625)[0]), o, None, 4)['ok'])
        self.assertFalse(X.data_check(self._masked(o, 625), drel(X.want_ptrs(625)[0]), o[:4022], l1(625), 4)['ok'])
        self.assertFalse(X.data_check(o + b'\0' * 8, drel(X.want_ptrs(4024)[0]), o, l1(4024), 58)['ok'])           # longer than original
        self.assertFalse(X.data_check(None, [], o, l1(625), 4)['ok'])

    def _functions(self, k):
        a0 = X.FUNCS[0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s], verdict='MATCH', bytes=0, refs_differ=0,
                     refs_unverified=0, data_sections={'__DATA,__data': 'ok'}) for n, a, s in X.FUNCS[:k]]

    def test_judge(self):
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = X.want_places()
        self.assertEqual(pl, {'__TEXT,__text': '0xf00b374c', '__DATA,__data': '0xf011e198'})
        g4 = G(fake_ob(), fake_syms())
        g58 = G(fake_ob(k=58, data=4024), fake_syms(58))
        r = X.judge(True, True, True, g4, ok, pl, self._functions(4), True, True, True)
        self.assertEqual((r['status'], r['supported'], r['prefix_ok'], r['k'], r['matched']), ('prefix 4/58 supported', False, True, 4, 4))
        r = X.judge(True, True, True, g58, ok, pl, self._functions(58), True, True, True)
        self.assertEqual((r['status'], r['supported']), ('supported', True))
        self.assertEqual(X.judge(True, True, True, g4, ok, pl, self._functions(4), True, True, False)['status'], 'stderr')
        self.assertEqual(X.judge(True, True, True, g4, ok, pl, self._functions(4), True, False, True)['status'], 'not supported')
        self.assertEqual(X.judge(True, True, True, g4, dict(verdict='NOT_MATCH', reasons=['x']), pl, self._functions(4), True, True, True)['status'], 'not supported')
        f = self._functions(4); f[2]['verdict'] = 'DIFF'; f[2]['bytes'] = 8
        r = X.judge(True, True, True, g4, ok, pl, f, True, True, True)
        self.assertEqual((r['status'], r['matched']), ('not supported', 3))
        f = self._functions(4); f[1]['data_sections'] = {'__DATA,__data': 'unverified'}
        self.assertEqual(X.judge(True, True, True, g4, ok, pl, f, True, True, True)['status'], 'not supported')
        f = self._functions(4); f[1]['names'] = ['_other']
        self.assertEqual(X.judge(True, True, True, g4, ok, pl, f, True, True, True)['status'], 'not supported')
        self.assertEqual(X.judge(True, True, True, g4, ok, pl, self._functions(3), True, True, True)['status'], 'not supported')
        pl2 = dict(pl); pl2['__DATA,__data'] = hex(X.DATA + 8)
        self.assertEqual(X.judge(True, True, True, g4, ok, pl2, self._functions(4), True, True, True)['status'], 'not supported')
        self.assertEqual(X.judge(True, True, True, g4, ok, pl, self._functions(4), False, True, True)['status'], 'invalid')
        self.assertEqual(X.judge(True, False, False, g4, ok, pl, None, True, True, True)['status'], 'preprocess failed')
        self.assertEqual(X.judge(True, True, False, g4, ok, pl, None, True, True, True)['status'], 'compile failed')
        gb = G(fake_ob(data=234), fake_syms())
        self.assertEqual(X.judge(True, True, True, gb, ok, pl, self._functions(4), True, True, True)['status'], 'gate')

    def test_reloc_targets(self):
        import struct
        raw = bytearray(64)
        ob = dict(sections=[dict(index=1, segname='__TEXT', sectname='__text', addr=0, size=16, offset=0,
                                 relocs=[dict(scattered=False, address=0, symbolnum=1, pcrel=1, length=2, extern=0, type=5),
                                         dict(scattered=False, address=4, symbolnum=0, pcrel=1, length=2, extern=1, type=5)]),
                            dict(index=2, segname='__DATA', sectname='__data', addr=16, size=16, offset=16,
                                 relocs=[dict(scattered=False, address=0, symbolnum=2, pcrel=0, length=2, extern=0, type=0),
                                         dict(scattered=False, address=4, symbolnum=2, pcrel=0, length=2, extern=0, type=0)])])
        raw[0:4] = struct.pack('>I', 0x40000002)          # call +8 -> 8, inside __text
        raw[16:20] = struct.pack('>I', 20)                 # -> 20, inside __data
        raw[20:24] = struct.pack('>I', 40)                 # -> 40, outside __data
        t = X.reloc_targets(ob, bytes(raw))
        self.assertEqual([(x[0], x[1], x[2], x[4], x[5]) for x in t],
                         [('__TEXT,__text', 0, 'WDISP30', 8, True), ('__DATA,__data', 0, 'VANILLA', 20, True), ('__DATA,__data', 4, 'VANILLA', 40, False)])

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        saved = (list(X.FUNCS), list(X.PTRS), list(X.DATA_DEFS), X.BEFORE)
        try:
            X.FUNCS[3] = ('_esp_abort', 0xf00b3ec4, 524)
            self.assertFalse(X.original_ok(O))
            X.FUNCS[:] = saved[0]
            del X.FUNCS[-1]
            self.assertFalse(X.original_ok(O))
            X.FUNCS[:] = saved[0]
            X.PTRS[:] = saved[1][:-1]
            self.assertFalse(X.original_ok(O))
            X.PTRS[:] = saved[1]
            X.DATA_DEFS[:] = saved[2][:-1]
            self.assertFalse(X.original_ok(O))
            X.DATA_DEFS[:] = saved[2]
            X.BEFORE = b' %d %x\n\x01'
            self.assertFalse(X.original_ok(O))
        finally:
            X.FUNCS[:] = saved[0]; X.PTRS[:] = saved[1]; X.DATA_DEFS[:] = saved[2]; X.BEFORE = saved[3]
        self.assertTrue(X.original_ok(O))

    def test_base(self):
        self.assertEqual(X.base_sha(), X.BASE_SHA)
        self.assertEqual(len(X.base_check()), 912)


if __name__ == '__main__':
    unittest.main(verbosity=2)
