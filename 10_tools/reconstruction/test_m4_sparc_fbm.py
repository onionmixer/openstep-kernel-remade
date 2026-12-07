#!/usr/bin/env python3
"""test_m4_sparc_fbm.py -- plan 986: tests of m4_sparc_fbm.py (pure parts and the original facts; expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_fbm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DEFINED = {n for n, a, s in X.FUNCS} | {n for n, a in X.DATA_SYMS} | {'_strcmp', '_ncg14', '_kernel_pmap'}
IMG = DEFINED | {'_abs_only'}


def fake_syms(u, ext=True):
    f = X.U[u]['funcs']
    a0 = f[0][1]
    s = [(n, 'SECT', '__text', ext, a - a0) for n, a, sz in f]
    return s + list(X.U[u]['data_defs']) + [('_strcmp', 'UNDF', None, True, 0), ('_ncg14', 'COMMON', None, True, 4)]


def drel(addrs):
    return [dict(scattered=False, address=a, symbolnum=2, pcrel=0, length=2, extern=0, type=0) for a in addrs]


def fake_ob(u, text=None, data=None, drelocs=None, talign=2, dalign=3, extra=None, syms=None):
    data = X.U[u]['dmax'] if data is None else data
    dr = drel(X.want_ptrs(u, data)[0]) if drelocs is None else drelocs
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else X.size_of(u), flags=0, align=talign,
                 nreloc=1, relocs=[dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=5)]),
            dict(index=2, segname='__DATA', sectname='__data', size=data, flags=0, align=dalign, nreloc=len(dr), relocs=dr)]
    if extra:
        secs.append(extra)
    s = [dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(u))]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=s)


def G(u, ob, syms, targets=(), defined=DEFINED, img=IMG):
    return X.gates(ob, syms, u, defined, img, list(targets))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        f = X.FUNCS
        self.assertEqual((len(f), sum(s for n, a, s in f)), (8, 0xf00bb6fc - 0xf00bb570))
        self.assertTrue(all(f[k][1] + f[k][2] == f[k + 1][1] for k in range(len(f) - 1)))
        self.assertEqual(list(X.U), ['fball', 'fbutil', 'cg14', 'sx', 's24'])
        self.assertEqual([X.size_of(u) for u in X.U], [396, 80, 120, 88, 108])
        self.assertEqual(X.U['fball']['funcs'], X.U['fbutil']['funcs'] + X.U['cg14']['funcs'] + X.U['sx']['funcs'] + X.U['s24']['funcs'])
        self.assertEqual(X.U['fball']['ptrs'], [36, 40, 140, 144, 216, 220])
        self.assertEqual(sorted((x[0], x[4]) for x in X.U['fball']['data_defs']), [('_cg14_ops', 32), ('_ns24', 208), ('_s24_ops', 212), ('_sx_ops', 136)])
        self.assertEqual([(X.U[u]['data'], X.U[u]['dmin'], X.U[u]['dmax'], X.U[u]['ptrs']) for u in ('fbutil', 'cg14', 'sx', 's24')],
                         [(0xf011fc40, 30, 32, []), (0xf011fc60, 104, 104, [4, 8]), (0xf011fcc8, 67, 72, [4, 8]), (0xf011fd10, 76, 88, [8, 12])])
        self.assertEqual(sorted((x[0], x[4]) for x in X.U['s24']['data_defs']), [('_ns24', 0), ('_s24_ops', 4)])
        self.assertEqual(X.U['cg14']['ptr_text'], {4: '_cg14_identify', 8: '_cg14_attach'})
        self.assertEqual(X.want_ptrs('sx', 70), ([4, 8], False))
        self.assertEqual(X.want_ptrs('fball', 38), ([], True))
        self.assertEqual(dict(X.forms_of({'fball': 'supported', 'fbutil': 'supported', 'cg14': 'supported', 'sx': 'not supported', 's24': 'supported'})),
                         {'F1': True, 'F4': False})
        self.assertEqual(dict(X.forms_of({'fball': 'stderr', 'fbutil': 'supported', 'cg14': 'supported', 'sx': 'supported', 's24': 'supported'})),
                         {'F1': False, 'F4': True})

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual((len(runs), len(exps)), (10, 5))
        for j, u in enumerate(X.U):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                             ('sparc', '-O2', 'src/' + X.U[u]['rel'], 'stage/P986p01__%s__%s.o' % (X.U[u]['key'], u)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/' + X.U[u]['rel']]))
        self.assertEqual(exps, ['EXPECT P986p01__A__fball.o', 'EXPECT P986p01__U__fbutil.o', 'EXPECT P986p01__C__cg14.o',
                                'EXPECT P986p01__X__sx.o', 'EXPECT P986p01__S__s24.o'])
        self.assertEqual(X.outputs_map(exps), {1: 'P986p01__A__fball.o', 3: 'P986p01__U__fbutil.o', 5: 'P986p01__C__cg14.o',
                                               7: 'P986p01__X__sx.o', 9: 'P986p01__S__s24.o'})
        self.assertEqual(X.commands_from(g, '12')[1][0], 'EXPECT P986p12__A__fball.o')
        for bad in ('00', '13', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_concat(self):
        head = '/* h */\n/* end of the shared head */\n'
        t = {'fbutil': head + 'A\n', 'cg14': head + 'B\n', 'sx': head + 'C\n', 's24': head + 'D\n'}
        self.assertEqual(X.concat_f1(t, head), head + 'A\nB\nC\nD\n')
        t['sx'] = 'x' + t['sx']
        with self.assertRaises(AssertionError):
            X.concat_f1(t, head)

    def test_gates(self):
        for u in X.U:
            g = G(u, fake_ob(u), fake_syms(u))
            self.assertTrue(X.gate_ok(g), (u, g))
            self.assertEqual((g['commons'], g['undefined']), (['_ncg14'], ['_strcmp']))
        s = [x for x in fake_syms('cg14') if x[0] != '_cg14_attach']                                            # a function missing
        self.assertFalse(X.gate_ok(G('cg14', fake_ob('cg14', syms=s, text=100), s)))
        self.assertFalse(X.gate_ok(G('cg14', fake_ob('cg14', text=124), fake_syms('cg14'))))
        s = fake_syms('sx', ext=False)
        self.assertFalse(X.gate_ok(G('sx', fake_ob('sx', syms=s), s)))
        s = fake_syms('sx')[:1] + [('_sx_attach', 'SECT', '__text', True, 72)] + fake_syms('sx')[2:]            # misplaced
        self.assertFalse(X.gate_ok(G('sx', fake_ob('sx', syms=s), s)))
        self.assertFalse(X.gate_ok(G('s24', fake_ob('s24', drelocs=drel([8])), fake_syms('s24'))))              # a pointer word missed
        self.assertFalse(X.gate_ok(G('s24', fake_ob('s24', drelocs=drel([8, 12, 16])), fake_syms('s24'))))
        self.assertFalse(X.gate_ok(G('fball', fake_ob('fball', data=38), fake_syms('fball'))))                  # a word cut
        self.assertFalse(X.gate_ok(G('cg14', fake_ob('cg14', extra=dict(index=3, segname='__DATA', sectname='__bss', size=4, flags=1, align=2,
                                                                        nreloc=0, relocs=[])), fake_syms('cg14'))))
        s = [x for x in fake_syms('s24') if x[0] != '_ns24']                                                    # a data symbol missing
        self.assertFalse(X.gate_ok(G('s24', fake_ob('s24', syms=s), s)))
        s = [x for x in fake_syms('s24') if x[0] != '_ns24'] + [('_ns24', 'SECT', '__data', False, 0)]          # made static
        self.assertFalse(X.gate_ok(G('s24', fake_ob('s24', syms=s), s)))
        s = fake_syms('fbutil') + [('_sccsid', 'SECT', '__data', False, 0)]                                     # local sccsid: recorded
        g = G('fbutil', fake_ob('fbutil', syms=s), s)
        self.assertTrue(X.gate_ok(g))
        self.assertEqual(g['local_data'], [('_sccsid', 0)])
        s = fake_syms('fbutil') + [('_abs_only', 'SECT', '__data', False, 0)]
        self.assertFalse(X.gate_ok(G('fbutil', fake_ob('fbutil', syms=s), s)))
        self.assertFalse(X.gate_ok(G('sx', fake_ob('sx'), fake_syms('sx') + [('_y', 'UNDF', None, True, 0)])))
        self.assertFalse(X.gate_ok(G('sx', fake_ob('sx'), fake_syms('sx') + [('_x', 'COMMON', None, True, 4)])))
        self.assertFalse(X.gate_ok(G('sx', fake_ob('sx'), fake_syms('sx'), [('__DATA,__data', 4, 'VANILLA', '__TEXT,__text', 0x5000, False)])))
        self.assertTrue(X.gate_ok(G('sx', fake_ob('sx', talign=3), fake_syms('sx'))))                           # T 0xf00bb638 % 8 = 0
        self.assertFalse(X.gate_ok(G('sx', fake_ob('sx', talign=4), fake_syms('sx'))))                        # 0xf00bb638 % 16 = 8
        self.assertFalse(X.gate_ok(G('fbutil', fake_ob('fbutil', dalign=7), fake_syms('fbutil'))))

    def _orig(self, u):
        import m5_sparc_probe as P
        return P.OrigImg('sparc').img.read(X.U[u]['data'], X.U[u]['dmax'])

    def _masked(self, u, o, n):
        b = bytearray(o[:n])
        for a in X.want_ptrs(u, n)[0]:
            b[a:a + 4] = bytes(4)
        return bytes(b)

    def test_data_check(self):
        for u, sizes in (('fball', (284, 288, 296)), ('fbutil', (30, 32)), ('cg14', (104,)), ('sx', (67, 68, 72)), ('s24', (76, 80, 88))):
            o = self._orig(u)
            for n in sizes:
                wp = X.want_ptrs(u, n)[0]
                l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=len(wp))
                r = X.data_check(u, self._masked(u, o, n), drel(wp), o, l1)
                self.assertTrue(r['ok'], (u, n, r))
        o = self._orig('s24')
        l1 = lambda u, n: dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=len(X.want_ptrs(u, n)[0]))
        self.assertFalse(X.data_check('s24', self._masked('s24', o, 72), drel([8, 12]), o, l1('s24', 72))['ok'])        # shorter than dmin
        b = bytearray(self._masked('s24', o, 80)); b[60] ^= 1
        self.assertFalse(X.data_check('s24', bytes(b), drel([8, 12]), o, l1('s24', 80))['ok'])
        self.assertFalse(X.data_check('s24', self._masked('s24', o, 80), drel([8]), o, dict(l1('s24', 80), references=1))['ok'])
        self.assertFalse(X.data_check('s24', self._masked('s24', o, 80), drel([8, 12]), o, None)['ok'])
        self.assertFalse(X.data_check('s24', o + b'\0' * 8, drel([8, 12]), o, l1('s24', 88))['ok'])                   # longer than dmax
        self.assertFalse(X.data_check('cg14', None, [], self._orig('cg14'), l1('cg14', 104))['ok'])

    def _functions(self, u):
        f = X.U[u]['funcs']
        a0 = f[0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s], verdict='MATCH', bytes=0, refs_differ=0,
                     refs_unverified=0, data_sections={'__DATA,__data': 'ok'}) for n, a, s in f]

    def test_judge(self):
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        for u in X.U:
            pl = X.want_places(u)
            g = G(u, fake_ob(u), fake_syms(u))
            r = X.judge(u, True, True, True, g, ok, pl, self._functions(u), True, True, True)
            self.assertEqual((r['status'], r['supported'], r['matched']), ('supported', True, len(X.U[u]['funcs'])), u)
        u = 'cg14'
        pl = X.want_places(u)
        self.assertEqual(pl, {'__TEXT,__text': '0xf00bb5c0', '__DATA,__data': '0xf011fc60'})
        g = G(u, fake_ob(u), fake_syms(u))
        self.assertEqual(X.judge(u, True, True, True, g, ok, pl, self._functions(u), True, True, False)['status'], 'stderr')
        self.assertEqual(X.judge(u, True, True, True, g, ok, pl, self._functions(u), True, False, True)['status'], 'not supported')
        self.assertEqual(X.judge(u, True, True, True, g, dict(verdict='NOT_MATCH', reasons=['x']), pl, self._functions(u), True, True, True)['status'],
                         'not supported')
        f = self._functions(u); f[0]['verdict'] = 'DIFF'; f[0]['bytes'] = 8
        r = X.judge(u, True, True, True, g, ok, pl, f, True, True, True)
        self.assertEqual((r['status'], r['matched']), ('not supported', 1))
        f = self._functions(u); f[1]['names'] = ['_other']
        self.assertEqual(X.judge(u, True, True, True, g, ok, pl, f, True, True, True)['status'], 'not supported')
        pl2 = dict(pl); pl2['__DATA,__data'] = hex(X.U[u]['data'] + 8)
        self.assertEqual(X.judge(u, True, True, True, g, ok, pl2, self._functions(u), True, True, True)['status'], 'not supported')
        self.assertEqual(X.judge(u, True, True, True, g, ok, pl, self._functions(u), False, True, True)['status'], 'invalid')
        self.assertEqual(X.judge(u, True, False, False, g, ok, pl, None, True, True, True)['status'], 'preprocess failed')
        self.assertEqual(X.judge(u, True, True, False, g, ok, pl, None, True, True, True)['status'], 'compile failed')
        gb = G(u, fake_ob(u, data=6), fake_syms(u))                                                            # a pointer word cut
        self.assertEqual(X.judge(u, True, True, True, gb, ok, pl, self._functions(u), True, True, True)['status'], 'gate')

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        saved = (list(X.FUNCS), list(X.DATA_SYMS), list(X.STRINGS), dict(X.TEXT_PTRS), list(X.ZEROS))
        try:
            X.FUNCS[3] = ('_cg14_attach', 0xf00bb628, 16)
            self.assertFalse(X.original_ok(O))
            X.FUNCS[:] = saved[0]
            X.DATA_SYMS[:] = saved[1][:-1]
            self.assertFalse(X.original_ok(O))
            X.DATA_SYMS[:] = saved[1]
            X.STRINGS[1] = (0xf011fc98, b'SUNW,cgfourteen!')
            self.assertFalse(X.original_ok(O))
            X.STRINGS[:] = saved[2]
            del X.TEXT_PTRS[0xf011fd1c]
            self.assertFalse(X.original_ok(O))
            X.TEXT_PTRS.update(saved[3])
            X.ZEROS.append((0xf011fd68, 0xf011fd6c))
            self.assertFalse(X.original_ok(O))
        finally:
            X.FUNCS[:] = saved[0]; X.DATA_SYMS[:] = saved[1]; X.STRINGS[:] = saved[2]; X.TEXT_PTRS.clear(); X.TEXT_PTRS.update(saved[3])
            X.ZEROS[:] = saved[4]
        self.assertTrue(X.original_ok(O))

    def test_base(self):
        self.assertEqual(X.base_sha(), X.BASE_SHA)
        self.assertEqual(len(X.base_check()), 912)


if __name__ == '__main__':
    unittest.main(verbosity=2)
