#!/usr/bin/env python3
"""test_m4_sparc_cdm.py -- plan 995: tests of m4_sparc_cdm.py (pure parts and the original checks; expectations rebuilt here from addresses,
negative cases as amended in plan 995.4)."""
import sys, os, unittest, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_cdm as G
import m5_sparc_probe as P

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)
        cls.O = P.OrigImg('sparc')

    def test_constants(self):
        a = [0xf00b1870, 0xf00b1a1c, 0xf00b1a6c, 0xf00b1abc, 0xf00b1b8c, 0xf00b1bdc, 0xf00b1bf0, 0xf00b1c0c, 0xf00b1c90, 0xf00b1f44, 0xf00b2048,
             0xf00b20d4, 0xf00b2110, 0xf00b2260, 0xf00b2310, 0xf00b237c, 0xf00b2388]
        f = G.F_K + G.FUNCS
        self.assertEqual([x for n, x, s in f], a[:-1])
        self.assertEqual([s for n, x, s in f], [a[i + 1] - a[i] for i in range(16)])
        self.assertEqual({u: sum(s for n, x, s in G.U[u]['funcs']) for u in G.U},
                         {'cdall': 0xf00b2388 - 0xf00b1c0c, 'ccf': 0xf00b20d4 - 0xf00b1c0c, 'dma': 0xf00b2388 - 0xf00b20d4,
                          'cplus': 0xf00b20d4 - 0xf00b1870})
        # (data, dmin, dmax): content ends ("true\0" ends 0xf011d1d5, the last dma string ends 0xf011d2a0) and the next data place
        want = {'cdall': (0xf011d158, 0xf011d2a0 - 0xf011d158, 0xf011d2a0 - 0xf011d158),
                'ccf': (0xf011d158, 0xf011d1d5 - 0xf011d158, 0xf011d1d8 - 0xf011d158),
                'dma': (0xf011d1d8, 0xf011d2a0 - 0xf011d1d8, 0xf011d2a0 - 0xf011d1d8),
                'cplus': (0xf011d158, 0xf011d1d5 - 0xf011d158, 0xf011d1d8 - 0xf011d158)}
        self.assertEqual({u: (G.U[u]['data'], G.U[u]['dmin'], G.U[u]['dmax']) for u in G.U}, want)
        self.assertEqual({u: G.U[u]['ptrs'] for u in G.U}, {'cdall': [0x88, 0x8c], 'ccf': [], 'dma': [8, 12], 'cplus': []})
        self.assertEqual({u: [(x[0], x[4]) for x in G.U[u]['data_defs']] for u in G.U},
                         {'cdall': [('_ndma_map', 0x80), ('_dma_ops', 0x84)], 'ccf': [], 'dma': [('_ndma_map', 0), ('_dma_ops', 4)], 'cplus': []})
        self.assertFalse(set(G.U) & set(G.FBM.U))
        self.assertEqual(list(G.FORMS.items()), [('C1', ['cdall']), ('C2', ['ccf', 'dma']), ('C3', ['cplus', 'dma'])])
        for f_, us in G.FORMS.items():                                   # every form covers the nine functions once
            self.assertEqual(sorted(n for u in us for n, x, s in G.U[u]['funcs'] if x >= G.T0), sorted(n for n, x, s in G.FUNCS), f_)
        self.assertEqual(len(G.STRINGS), 15)
        self.assertEqual(G.U['cplus']['funcs'][0][0], '_cnopen')

    def test_base_pin(self):
        r = json.load(open(G.REC994[0]))
        self.assertEqual(r['inputs'][G.BASE + '.manifest.json'], G.BASE_SHA)
        self.assertEqual(G.sha(G.BASE + '.manifest.json'), G.BASE_SHA)
        self.assertEqual(G.sha(G.FP_BASE), r['inputs'][G.FP_BASE])
        self.assertTrue(G.sha(G.REC994[0]).startswith(G.REC994[1]))
        self.assertEqual(G.sha(G.CONS07[0]), G.CONS07[1])

    def test_commands(self):
        runs, exps = G.commands('01')
        self.assertEqual(len(runs), 8)
        files = {'cdall': 'bsd/dev/sparc/consdma', 'ccf': 'bsd/dev/sparc/consconf', 'dma': 'bsd/dev/sparc/dma', 'cplus': 'machdep/i386/consplus'}
        keys = {'cdall': 'A', 'ccf': 'C', 'dma': 'D', 'cplus': 'P'}
        self.assertEqual(exps, ['EXPECT P995p01__%s__%s.o' % (keys[u], u) for u in G.U])
        for j, u in enumerate(G.U):
            self.assertTrue(runs[2 * j].endswith(' -M src/src/%s.c' % files[u]))
            self.assertTrue(runs[2 * j + 1].endswith(' -c src/src/%s.c -o stage/P995p01__%s__%s.o' % (files[u], keys[u], u)))
            self.assertIn('-arch sparc', runs[2 * j + 1])
        self.assertEqual(G.outputs_map(exps), {2 * j + 1: 'P995p01__%s__%s.o' % (keys[u], u) for j, u in enumerate(G.U)})
        with self.assertRaises(AssertionError):
            G.vid('13')

    def test_view_restores(self):
        for u in G.U:
            self.assertNotIn(u, G.FBM.U)
            with G._FbmView(u) as F:
                self.assertIs(F.U[u], G.U[u])
            self.assertNotIn(u, G.FBM.U)
            self.assertEqual(G.want_places(u), {'__TEXT,__text': hex(G.U[u]['funcs'][0][1]), '__DATA,__data': hex(G.U[u]['data'])})
        self.assertEqual(G.want_places('cplus')['__TEXT,__text'], '0xf00b1870')

    def test_data_check(self):
        """every length dmin..dmax passes with the original bytes and the unit's pointer relocations; outside fails; negatives."""
        for u in G.U:
            un = G.U[u]
            orig = self.O.img.read(un['data'], un['dmax'])
            for n in range(un['dmin'] - 1, un['dmax'] + 2):
                rl = [dict(type=0, length=2, pcrel=False, address=a) for a in un['ptrs'] if a + 4 <= n]
                l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=len(rl))
                db = (orig + b'\0' * 8)[:n]
                self.assertEqual(G.data_check(u, db, rl, orig, l1)['ok'], un['dmin'] <= n <= un['dmax'], (u, n))
            n = un['dmin']
            rl = [dict(type=0, length=2, pcrel=False, address=a) for a in un['ptrs']]
            l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=len(rl))
            bad = bytearray(orig[:n]); bad[n - 2] ^= 1
            self.assertFalse(G.data_check(u, bytes(bad), rl, orig, l1)['ok'], u)
            if rl:                                                       # a missing or a moved pointer relocation
                self.assertFalse(G.data_check(u, orig[:n], rl[1:], orig, dict(l1, references=len(rl) - 1))['ok'], u)
                mv = [dict(r, address=r['address'] + 4) for r in rl]
                self.assertFalse(G.data_check(u, orig[:n], mv, orig, l1)['ok'], u)
            self.assertFalse(G.data_check(u, orig[:n], rl, orig, dict(l1, byte_differences=1))['ok'], u)
            self.assertFalse(G.data_check(u, None, rl, orig, l1)['ok'], u)
            if un['dmax'] > un['dmin']:                                  # a non-zero uncovered tail of the original
                o2 = bytearray(orig); o2[-1] = 1
                self.assertFalse(G.data_check(u, orig[:n], rl, bytes(o2), l1)['ok'], u)
            st = [a - un['data'] for a, s in G.STATICS if un['data'] <= a < un['data'] + n]
            for k in st:                                                 # a changed static initial byte
                b2 = bytearray(orig[:n]); b2[k] ^= 0x10
                self.assertFalse(G.data_check(u, bytes(b2), rl, orig, l1)['ok'], (u, k))
            self.assertNotIn(u, G.FBM.U)

    def test_judge(self):
        u = 'dma'
        fs = [dict(names=[n], section='__TEXT,__text', range=[x - G.TM, x - G.TM + s], image_range=[x, x + s], verdict='MATCH', bytes=0,
                   refs_differ=0, refs_unverified=0, data_sections={'__DATA,__data': 'ok'}) for n, x, s in G.F_D]
        g = dict(a=True, commons=[], undefined=['_x'], data_size=200, local_data=[])
        l1 = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = G.want_places(u)
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, fs, True, True, True)['status'], 'supported')
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, fs, True, True, False)['status'], 'stderr')
        self.assertEqual(G.judge(u, True, True, True, dict(g, a=False), l1, pl, fs, True, True, True)['status'], 'gate')
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, fs, True, False, True)['status'], 'not supported')
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, fs[:4], True, True, True)['status'], 'not supported')
        self.assertEqual(G.judge('ccf', True, True, True, g, l1, pl, fs, True, True, True)['status'], 'not supported')   # other unit's places
        self.assertEqual(G.judge(u, True, True, True, g, dict(l1, reasons=['x']), pl, fs, True, True, True)['status'], 'not supported')
        f2 = [dict(fs[0])] + [dict(x) for x in fs[1:4]] + [dict(fs[4], verdict='DIFF', bytes=4)]
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, f2, True, True, True), dict(status='not supported', supported=False, matched=4))
        self.assertEqual(G.judge(u, True, True, False, None, None, None, None, True, False, True)['status'], 'compile failed')
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, fs, False, True, True)['status'], 'invalid')
        self.assertFalse(set(G.U) & set(G.FBM.U))

    def test_forms(self):
        st = {u: 'supported' for u in G.U}
        self.assertEqual(dict(G.forms_of(st)), {'C1': True, 'C2': True, 'C3': True})
        self.assertEqual(dict(G.forms_of(dict(st, cdall='gate'))), {'C1': False, 'C2': True, 'C3': True})
        self.assertEqual(dict(G.forms_of(dict(st, dma='stderr'))), {'C1': True, 'C2': False, 'C3': False})
        self.assertEqual(dict(G.forms_of(dict(st, cplus='not supported'))), {'C1': True, 'C2': True, 'C3': False})

    def test_compose(self):
        h = '/* h */\nstruct a;\n' + G.MARK
        c, d, k = '\nint c;\n', '\nint d;\n', '/* cons.c */\nint k;\n'
        t = dict(ccf=h + c, dma=h + d, cdall=h + c + d, cplus=k + '\n' + h + c)
        self.assertTrue(G.compose(t, k))
        self.assertFalse(G.compose(dict(t, cdall=h + d + c), k))
        self.assertFalse(G.compose(dict(t, cplus=k + h + c), k))                     # the newline between cons.c and the head
        self.assertFalse(G.compose(t, k + ' '))                                      # another cons.c text (wrong C3 origin)
        self.assertFalse(G.compose(dict(t, cplus=k + '\n' + h + c + d), k))
        with self.assertRaises(AssertionError):
            G.compose(dict(t, dma='/* other */\n' + G.MARK + d), k)
        with self.assertRaises(AssertionError):
            G.compose(dict(t, cdall=h + c + G.MARK + d), k)

    def test_commons(self):
        gaps = G.common_gaps(self.O, G.COMMON_NAMES + ['_tthiwat', '_nosuchname'])
        self.assertEqual(sorted(gaps), sorted(G.COMMON_NAMES + ['_tthiwat']))
        self.assertEqual([gaps[n] for n in ('_cons', '_zs_tty', '_dma_map', '_mousedev')], [[136, '__common'], [544, '__common'], [8, '__common'],
                                                                                          [8, '__common']])
        self.assertEqual(gaps['_tthiwat'], [0xf010b760 - 0xf010b720, '__data'])       # a shared-header COMMON defined in the original __data
        self.assertTrue(G.commons_check([('_dma_map', 4), ('_cons', 136), ('_tthiwat', 64)], gaps))
        self.assertTrue(G.commons_check([], gaps))
        self.assertFalse(G.commons_check([('_cons', 137)], gaps))
        self.assertFalse(G.commons_check([('_dma_map', 0)], gaps))
        self.assertFalse(G.commons_check([('_nosuchname', 4)], gaps))

    def test_original(self):
        self.assertTrue(G.original_ok(self.O))
        for name, bad in (('STRINGS', [(0xf011d158, b'zS\0')] + G.STRINGS[1:]),
                          ('STATICS', [(0xf011d17a, b'\xff\xfe'), G.STATICS[1]]),
                          ('WORDS', [(0xf011d1d8, 0), (0xf011d1dc, 2)]),
                          ('TEXT_PTRS', {0xf011d1e0: '_dmaattach', 0xf011d1e4: '_dmaidentify'}),       # swapped targets
                          ('DATA_SYMS', G.DATA_SYMS[:1]),
                          ('DLEFT', ('_nchrdev', 0xf011d150)),
                          ('DRIGHT', '_scsi_conf'),
                          ('RIGHT', '_mmwrite'),
                          ('F_K', G.F_K[:6] + [('_cnputc', 0xf00b1bf0, 24)])):
            save = getattr(G, name)
            try:
                setattr(G, name, bad)
                self.assertFalse(G.original_ok(self.O), name)
            finally:
                setattr(G, name, save)
        self.assertTrue(G.original_ok(self.O))


if __name__ == '__main__':
    unittest.main(verbosity=2)
