#!/usr/bin/env python3
"""test_m4_sparc_edm.py -- plan 967: tests of m4_sparc_edm.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_edm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DD = [('_espdma_ops', 'SECT', '__data', True, 0)]
LOC = ('_espdma_unit', 'SECT', '__data', False, X.LOCAL_DATA)


def fake_ob(text=None, data=None, bss=False, syms=None, relocs=(), dalign=3):
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else 408, flags=0, align=2, relocs=list(relocs)),
            dict(index=2, segname='__DATA', sectname='__data', size=data if data is not None else 219, flags=0, align=dalign, relocs=[])]
    if bss:
        secs.append(dict(index=3, segname='__DATA', sectname='__bss', size=4, flags=1, align=2, relocs=[]))
    sy = [dict(name=n, stab=False, kind=k, ext=e) for n, k, ss, e, v in (syms if syms is not None else fake_syms())]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=sy)


def fake_syms():
    a0 = X.FUNCS[0][1]
    s = [(n, 'SECT', '__text', True, a - a0) for n, a, sz in X.FUNCS]
    return s + list(DD) + [LOC, ('_printf', 'UNDF', None, True, 0), ('_ndma_map', 'UNDF', None, True, 0), ('_dma_map', 'COMMON', None, True, 4)]


def rel(a, t=0, length=2, pcrel=False):
    return dict(scattered=False, address=a, symbolnum=1, pcrel=pcrel, length=length, extern=False, type=t)


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_unit(self):
        self.assertEqual(sum(s for n, a, s in X.FUNCS), 0xf00b9654 - 0xf00b94bc)
        self.assertTrue(all(X.FUNCS[k][1] + X.FUNCS[k][2] == X.FUNCS[k + 1][1] for k in range(len(X.FUNCS) - 1)))
        self.assertEqual((X.FUNCS[0][1], X.FUNCS[-1][1] + X.FUNCS[-1][2]), (0xf00b94bc, 0xf00b9654))
        self.assertEqual(len(X.FUNCS), 3)
        self.assertEqual(X.DATA + X.DATA_LEN[1], 0xf011facc)
        self.assertEqual(X.NEIGHBOURS[0][1] + X.NEIGHBOURS[0][2], X.FUNCS[0][1])
        self.assertEqual(X.DATA - len(X.SCCS_BEFORE), 0xf011f9c8)
        self.assertEqual((X.LOCAL_TEXT, X.LOCAL_DATA, X.LOCAL_SIZE, X.RELOC_ADDRS, X.MAX_ITER), ([], 63, 1, [4, 8], 8))

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual(len(runs), 2)
        c = runs[1].split()
        self.assertEqual(len(c), len(x))
        self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
        self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]), ('sparc', '-O2', 'src/src/bsd/dev/sparc/espdma.c', 'stage/P967p01__E1__espdma.o'))
        self.assertEqual(runs[0], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/bsd/dev/sparc/espdma.c']))
        self.assertEqual(exps, ['EXPECT P967p01__E1__espdma.o'])
        for bad in ('00', '09'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)
        with self.assertRaises(AssertionError):
            X.commands_from(g.replace(' -c src/src/machdep/i386/machdep.c ', ' -c src/src/machdep/i386/machdepX.c '), '01')

    def test_paths(self):
        self.assertEqual((X.stage('01'), X.rid('01'), X.cand('01'), X.out('01')),
                         ('08_build/runs/tools/m4p967-p01-stage', 'm4p967-sparc-p01', 'scratch/p967/iter/p01/espdma.c', 'P967p01__E1__espdma.o'))
        self.assertEqual(X.fp('08'), ('08_build/artifacts/m4p967/p08-tools-pre.txt', '08_build/artifacts/m4p967/p08-tools-post.txt'))

    def test_gates(self):
        names = {'_dma_map', '_printf'}
        self.assertTrue(X.gate_ok(X.gates(fake_ob(), fake_syms(), names, DD)))
        self.assertTrue(X.gate_ok(X.gates(fake_ob(data=220), fake_syms(), names, DD)))
        for bad in (dict(text=404), dict(data=218), dict(data=221), dict(bss=True)):
            self.assertFalse(X.gate_ok(X.gates(fake_ob(**bad), fake_syms(), names, DD)), bad)
        s = fake_syms(); s[2] = (s[2][0], 'SECT', '__text', False, s[2][4])                    # espdmaintr made static
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), s, names, DD)))
        s = fake_syms(); s[3] = ('_espdma_ops', 'SECT', '__data', True, 8)                     # data symbol moved
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), s, names, DD)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), fake_syms() + [('_q', 'COMMON', None, True, 4)], names, DD)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), fake_syms() + [('_printf', 'UNDF', None, True, 0)], names, DD)))
        g = X.gates(fake_ob(), fake_syms(), names, DD)
        self.assertEqual((g['commons'], g['undefined']), (['_dma_map'], ['_ndma_map', '_printf']))

    def test_local_data(self):
        names = {'_dma_map', '_printf'}
        def ok(sy, **kw):
            img = kw.pop('image', names)
            return X.gate_ok(X.gates(fake_ob(syms=sy, **kw), sy, names, DD, img))
        base = fake_syms()
        self.assertTrue(ok(base))
        self.assertTrue(ok([x for x in base if x != LOC] + [('_other', 'SECT', '__data', False, X.LOCAL_DATA)]))
        self.assertFalse(ok([x for x in base if x != LOC]))                                     # none
        self.assertFalse(ok(base + [('_two', 'SECT', '__data', False, X.LOCAL_DATA)]))          # two
        self.assertFalse(ok([x for x in base if x != LOC] + [('_espdma_unit', 'SECT', '__data', False, 64)]))     # elsewhere
        self.assertFalse(ok([x for x in base if x != LOC] + [('_espdma_unit', 'SECT', '__data', True, 63)]))      # external
        self.assertFalse(ok([x for x in base if x != LOC] + [('_espdma_unit', 'SECT', '__bss', False, 63)]))      # in __bss
        self.assertFalse(ok(base, image={'_espdma_unit'} | names))                              # an image name on a local definition
        k = [x[0] for x in base].index('_espdma_unit')
        r = dict(scattered=False, address=8, symbolnum=k, pcrel=False, length=2, extern=True, type=0)
        self.assertFalse(ok(base, relocs=[r]))
        self.assertFalse(ok(base, dalign=5))                                                    # 0xf011f9f0 is not a multiple of 32

    def test_data_check_e(self):
        orig = bytearray(20)
        orig[4:8] = b'\xf0\x0b\x94\xbc'; orig[8:12] = b'\xf0\x0b\x94\xf8'; orig[12:16] = b'abc\0'
        orig = bytes(orig)
        st = [(12, b'abc\0')]
        obj = bytearray(orig[:16]); obj[4:8] = bytes(4); obj[8:12] = b'\0\0\0\x3c'
        l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=2)
        r = X.data_check_e(bytes(obj), [rel(4), rel(8)], orig, st, l1)
        self.assertTrue(r['ok'] and r['reloc_addrs_ok'] and r['uncovered'] == 4)
        self.assertTrue(X.data_check_e(bytes(obj), [rel(8), rel(4)], orig, st, l1)['ok'])                 # order does not matter
        o3 = bytearray(orig); o3[0:4] = b'\xf0\x0b\x94\xbc'
        ob3 = bytearray(obj); ob3[0:4] = bytes(4)
        r = X.data_check_e(bytes(ob3), [rel(0), rel(4), rel(8)], bytes(o3), st, dict(l1, references=3))
        self.assertTrue(r['masked_prefix'] and not r['reloc_addrs_ok'] and not r['ok'])       # an extra relocation
        self.assertFalse(X.data_check_e(bytes(obj), [rel(4)], orig, st, dict(l1, references=1))['ok'])
        self.assertFalse(X.data_check_e(None, [], orig, st, l1)['ok'])

    def _functions(self):
        a0 = X.FUNCS[0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s], verdict='MATCH', bytes=0,
                     refs_differ=0, refs_unverified=0) for n, a, s in X.FUNCS]

    def test_judge(self):
        g = X.gates(fake_ob(), fake_syms(), {'_dma_map', '_printf'}, DD)
        f = self._functions()
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = X.want_places()
        self.assertTrue(X.judge(True, True, True, g, ok, pl, f, True, True, True)['supported'])
        for se in (False, None, 1):
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f, True, True, se)['supported'], se)   # stderr not empty
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f, True, False, True)['supported'])
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f, False, True, True)['supported'])
        self.assertEqual(X.judge(False, True, True, g, ok, pl, f, True, True, True)['status'], 'invalid')
        self.assertEqual(X.judge(True, False, False, None, None, None, None, True, False, None)['status'], 'preprocess failed')
        self.assertEqual(X.judge(True, True, False, None, None, None, None, True, False, None)['status'], 'compile failed')
        self.assertFalse(X.judge(True, True, True, g, dict(verdict='NOT_MATCH', reasons=['x']), pl, f, True, True, True)['supported'])
        for k, v in (('bytes', 4), ('refs_differ', 1), ('refs_unverified', 1), ('verdict', 'MATCH_UNVERIFIED'), ('range', [0, 64])):
            f2 = copy.deepcopy(f); f2[1][k] = v
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f2, True, True, True)['supported'], k)
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f[:-1], True, True, True)['supported'])
        self.assertFalse(X.judge(True, True, True, g, ok, dict(pl, **{'__DATA,__data': hex(0xf011f9ec)}), f, True, True, True)['supported'])
        g2 = X.gates(fake_ob(bss=True), fake_syms(), {'_dma_map', '_printf'}, DD)
        self.assertEqual(X.judge(True, True, True, g2, ok, pl, f, True, True, True)['status'], 'gate')

    def test_original(self):
        import m5_sparc_probe as P
        ok, dd, st, orig = X.original_facts(P.OrigImg('sparc'))
        self.assertTrue(ok)
        self.assertEqual((dd, len(st), len(orig)), (DD, 5, 220))
        self.assertEqual([k for k, s in st], [56, 64, 112, 144, 184])
        self.assertEqual(st[0], (56, b'espdma\0'))
        self.assertEqual(orig[63:64], b'\0')


if __name__ == '__main__':
    unittest.main(verbosity=2)
