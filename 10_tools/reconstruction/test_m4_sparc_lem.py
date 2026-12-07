#!/usr/bin/env python3
"""test_m4_sparc_lem.py -- plan 991: tests of m4_sparc_lem.py (pure parts and the original checks; expectations rebuilt here, negative cases)."""
import sys, os, unittest, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_lem as G
import m5_sparc_probe as P

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)
        cls.O = P.OrigImg('sparc')

    def test_constants(self):
        a = [0xf00c2e6c, 0xf00c2e90, 0xf00c2eac, 0xf00c2ed0, 0xf00c2eec, 0xf00c2f04]
        self.assertEqual([s for n, x, s in G.FUNCS], [a[i + 1] - a[i] for i in range(5)])
        self.assertEqual(sum(s for n, x, s in G.FUNCS), G.T1 - G.T0)
        self.assertEqual({u: sum(s for n, x, s in G.U[u]['funcs']) for u in G.U},
                         {'leall': 152, 'lebuf': 0xf00c2eac - 0xf00c2e6c, 'ledma': 0xf00c2f04 - 0xf00c2eac, 'ledma3': 0xf00c2eec - 0xf00c2eac,
                          'ledbg': 0xf00c2f04 - 0xf00c2eec})
        # (data, dmin, dmax) rebuilt from the original places: content ends and next data symbol / D1
        want = {'leall': (0xf01213c0, 0xf012144c - 0xf01213c0, 0xf0121450 - 0xf01213c0),
                'lebuf': (0xf01213c0, 0xf0121401 - 0xf01213c0, 0xf0121408 - 0xf01213c0),
                'ledma': (0xf0121408, 0xf012144c - 0xf0121408, 0xf0121450 - 0xf0121408),
                'ledma3': (0xf0121408, 0xf0121446 - 0xf0121408, 0xf0121448 - 0xf0121408),
                'ledbg': (0xf0121448, 0xf012144c - 0xf0121448, 0xf0121450 - 0xf0121448)}
        self.assertEqual({u: (G.U[u]['data'], G.U[u]['dmin'], G.U[u]['dmax']) for u in G.U}, want)
        self.assertEqual({u: G.U[u]['ptrs'] for u in G.U}, {'leall': [4, 8, 76, 80], 'lebuf': [4, 8], 'ledma': [4, 8], 'ledma3': [4, 8], 'ledbg': []})
        self.assertEqual({u: [(x[0], x[4]) for x in G.U[u]['data_defs']] for u in G.U},
                         {'leall': [('_lebuf_ops', 0), ('_ledma_ops', 72), ('_ResetDebug', 136)], 'lebuf': [('_lebuf_ops', 0)],
                          'ledma': [('_ledma_ops', 0), ('_ResetDebug', 64)], 'ledma3': [('_ledma_ops', 0)], 'ledbg': [('_ResetDebug', 0)]})
        self.assertFalse(set(G.U) & set(G.FBM.U))
        self.assertEqual(list(G.FORMS.items()), [('L1', ['leall']), ('L2', ['lebuf', 'ledma']), ('L3', ['lebuf', 'ledma3', 'ledbg'])])
        for f, us in G.FORMS.items():                                   # every form covers the five functions once
            self.assertEqual(sorted(n for u in us for n, x, s in G.U[u]['funcs']), sorted(n for n, x, s in G.FUNCS), f)

    def test_base_pin(self):
        r = json.load(open(G.REC989[0]))
        self.assertEqual(r['inputs'][G.BASE + '.manifest.json'], G.BASE_SHA)
        self.assertEqual(G.sha(G.BASE + '.manifest.json'), G.BASE_SHA)
        self.assertEqual(G.sha(G.FP_BASE), r['inputs'][G.FP_BASE])
        self.assertTrue(G.sha(G.REC989[0]).startswith(G.REC989[1]))

    def test_commands(self):
        runs, exps = G.commands('01')
        self.assertEqual(len(runs), 10)
        files = {'leall': 'leall', 'lebuf': 'lebuffer', 'ledma': 'ledma', 'ledma3': 'ledma3', 'ledbg': 'ledebug'}
        keys = {'leall': 'A', 'lebuf': 'B', 'ledma': 'D', 'ledma3': 'M', 'ledbg': 'G'}
        self.assertEqual(exps, ['EXPECT P991p01__%s__%s.o' % (keys[u], u) for u in G.U])
        for j, u in enumerate(G.U):
            self.assertTrue(runs[2 * j].endswith(' -M src/src/bsd/dev/sparc/%s.c' % files[u]))
            self.assertTrue(runs[2 * j + 1].endswith(' -c src/src/bsd/dev/sparc/%s.c -o stage/P991p01__%s__%s.o' % (files[u], keys[u], u)))
            self.assertIn('-arch sparc', runs[2 * j + 1])
        self.assertEqual(G.outputs_map(exps), {2 * j + 1: 'P991p01__%s__%s.o' % (keys[u], u) for j, u in enumerate(G.U)})
        with self.assertRaises(AssertionError):
            G.vid('13')

    def test_view_restores(self):
        for u in G.U:
            self.assertNotIn(u, G.FBM.U)
            with G._FbmView(u) as F:
                self.assertIs(F.U[u], G.U[u])
            self.assertNotIn(u, G.FBM.U)
            self.assertEqual(G.want_places(u), {'__TEXT,__text': hex(G.U[u]['funcs'][0][1]), '__DATA,__data': hex(G.U[u]['data'])})
            self.assertNotIn(u, G.FBM.U)
        with self.assertRaises(AssertionError):
            with G._FbmView('fball'):
                pass
        try:
            with G._FbmView('lebuf'):
                raise KeyError('x')
        except KeyError:
            pass
        self.assertNotIn('lebuf', G.FBM.U)

    def test_data_check(self):
        """plan 991.4 amendment 4: every length dmin..dmax passes with the original bytes and the unit's pointer relocations; outside fails."""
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
            if rl:
                self.assertFalse(G.data_check(u, orig[:n], rl[1:], orig, dict(l1, references=len(rl) - 1))['ok'], u)
            self.assertFalse(G.data_check(u, orig[:n], rl, orig, dict(l1, byte_differences=1))['ok'], u)
            self.assertFalse(G.data_check(u, None, rl, orig, l1)['ok'], u)
            self.assertNotIn(u, G.FBM.U)

    def test_judge(self):
        u = 'lebuf'
        fs = [dict(names=['_lebufidentify'], section='__TEXT,__text', range=[0, 36], image_range=[0xf00c2e6c, 0xf00c2e90], verdict='MATCH', bytes=0,
                   refs_differ=0, refs_unverified=0, data_sections={'__DATA,__data': 'ok'}),
              dict(names=['_lebufattach'], section='__TEXT,__text', range=[36, 64], image_range=[0xf00c2e90, 0xf00c2eac], verdict='MATCH', bytes=0,
                   refs_differ=0, refs_unverified=0, data_sections={})]
        g = dict(a=True, commons=[], undefined=['_x'], data_size=65, local_data=[])
        l1 = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = G.want_places(u)
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, fs, True, True, True)['status'], 'supported')
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, fs, True, True, False)['status'], 'stderr')
        self.assertEqual(G.judge(u, True, True, True, dict(g, a=False), l1, pl, fs, True, True, True)['status'], 'gate')
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, fs, True, False, True)['status'], 'not supported')
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, fs[:1], True, True, True)['status'], 'not supported')
        self.assertEqual(G.judge('ledma3', True, True, True, g, l1, pl, fs, True, True, True)['status'], 'not supported')   # other unit's places
        f2 = [dict(fs[0]), dict(fs[1], verdict='DIFF', bytes=4)]
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, f2, True, True, True), dict(status='not supported', supported=False, matched=1))
        self.assertEqual(G.judge(u, True, True, False, None, None, None, None, True, False, True)['status'], 'compile failed')
        self.assertEqual(G.judge(u, True, True, True, g, l1, pl, fs, False, True, True)['status'], 'invalid')
        self.assertFalse(set(G.U) & set(G.FBM.U))

    def test_forms(self):
        st = {u: 'supported' for u in G.U}
        self.assertEqual(dict(G.forms_of(st)), {'L1': True, 'L2': True, 'L3': True})
        self.assertEqual(dict(G.forms_of(dict(st, leall='gate'))), {'L1': False, 'L2': True, 'L3': True})
        self.assertEqual(dict(G.forms_of(dict(st, lebuf='stderr'))), {'L1': True, 'L2': False, 'L3': False})
        self.assertEqual(dict(G.forms_of(dict(st, ledbg='not supported'))), {'L1': True, 'L2': True, 'L3': False})

    def test_compose(self):
        h = '/* h */\nstruct a;\n' + G.MARK
        b, m, g = '\nint b;\n', '\nint m;\n', '\nint g;\n'
        t = dict(lebuf=h + b, ledma3=h + m, ledbg=h + g, ledma=h + m + g, leall=h + b + m + g)
        self.assertTrue(G.compose(t))
        self.assertFalse(G.compose(dict(t, leall=h + b + g + m)))
        self.assertFalse(G.compose(dict(t, ledma=h + m)))
        self.assertFalse(G.compose(dict(t, ledma=h + m + g + '\n')))
        with self.assertRaises(AssertionError):
            G.compose(dict(t, ledbg='/* other */\n' + G.MARK + g))
        with self.assertRaises(AssertionError):
            G.compose(dict(t, leall=h + b + G.MARK + m + g))

    def test_original(self):
        self.assertTrue(G.original_ok(self.O))
        for name, bad in (('STRINGS', [(0xf01213f8, b'lebuffeR\0'), G.STRINGS[1]]),
                          ('NONZERO', {**G.NONZERO, 0xf0121448: 2}),
                          ('TEXT_PTRS', {k: v for k, v in G.TEXT_PTRS.items() if k != 0xf0121410}),
                          ('DATA_SYMS', G.DATA_SYMS[:2]),
                          ('W1', 0xf00c310c),
                          ('LEFT', ('_ev_lock', 0xf00c2e30))):
            save = getattr(G, name)
            try:
                setattr(G, name, bad)
                self.assertFalse(G.original_ok(self.O), name)
            finally:
                setattr(G, name, save)
        self.assertTrue(G.original_ok(self.O))


if __name__ == '__main__':
    unittest.main(verbosity=2)
