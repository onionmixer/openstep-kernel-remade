#!/usr/bin/env python3
"""test_m4_sparc_sgm.py -- plan 988: tests of m4_sparc_sgm.py (pure parts and the original checks; expectations rebuilt here, negative cases)."""
import sys, os, unittest, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_sgm as G
import m5_sparc_probe as P

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)
        cls.O = P.OrigImg('sparc')

    def test_constants(self):
        self.assertEqual([(n, a, s) for n, a, s in G.FUNCS], [('_sendsig', 0xf00aa484, 0xf00aa798 - 0xf00aa484),
                                                               ('_sigreturn', 0xf00aa798, 0xf00aa908 - 0xf00aa798)])
        self.assertEqual(sum(s for n, a, s in G.FUNCS), G.T1 - G.T0)
        u = G.U['unix_signal']
        self.assertEqual((u['dmin'], u['dmax']), (0xf011c051 - G.D0, G.D1 - G.D0))
        self.assertEqual(list(G.U), ['unix_signal'])
        self.assertEqual(G.STRINGS[1][0] - G.STRINGS[0][0], 48)
        self.assertEqual([a + len(s) for a, s in G.STRINGS], [0xf011c022, 0xf011c051])

    def test_base_pin(self):
        r = json.load(open(G.REC987[0]))
        self.assertEqual(r['inputs'][G.BASE + '.manifest.json'], G.BASE_SHA)
        self.assertEqual(G.sha(G.BASE + '.manifest.json'), G.BASE_SHA)
        self.assertEqual(G.sha(G.FP_BASE), r['inputs'][G.FP_BASE])

    def test_commands(self):
        runs, exps = G.commands('01')
        self.assertEqual(len(runs), 2)
        self.assertEqual(exps, ['EXPECT P988p01__G__unix_signal.o'])
        self.assertTrue(runs[0].endswith(' -M src/src/machdep/sparc/unix_signal.c'))
        self.assertTrue(runs[1].endswith(' -c src/src/machdep/sparc/unix_signal.c -o stage/P988p01__G__unix_signal.o'))
        self.assertIn('-arch sparc', runs[1])
        self.assertEqual(G.outputs_map(exps), {1: 'P988p01__G__unix_signal.o'})
        with self.assertRaises(AssertionError):
            G.vid('13')

    def test_view_restores(self):
        self.assertNotIn('unix_signal', G.FBM.U)
        with G._FbmView() as F:
            self.assertIs(F.U['unix_signal'], G.U['unix_signal'])
            self.assertEqual(F.want_ptrs('unix_signal', 96), ([], False))
        self.assertNotIn('unix_signal', G.FBM.U)
        self.assertEqual(G.want_places(), {'__TEXT,__text': hex(G.T0), '__DATA,__data': hex(G.D0)})
        self.assertNotIn('unix_signal', G.FBM.U)

    def test_data_check(self):
        orig = self.O.img.read(G.D0, 96)
        l1 = lambda n: dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=0)
        for n, want in ((88, False), (89, True), (96, True), (97, False)):
            db = (orig + b'\0')[:n]
            self.assertEqual(G.data_check(db, [], orig, l1(n))['ok'], want, n)
        bad = bytearray(orig[:89]); bad[10] ^= 1
        self.assertFalse(G.data_check(bytes(bad), [], orig, l1(89))['ok'])
        self.assertFalse(G.data_check(orig[:89], [dict(type=0, length=2, pcrel=False, address=0)], orig, l1(89))['ok'])
        self.assertFalse(G.data_check(orig[:89], [], orig, dict(byte_differences=1, refs_differ=0, refs_unverified=0, references=0))['ok'])
        self.assertFalse(G.data_check(None, [], orig, l1(0))['ok'])
        self.assertNotIn('unix_signal', G.FBM.U)

    def test_judge(self):
        fs = [dict(names=['_sendsig'], section='__TEXT,__text', range=[0, 788], image_range=[0xf00aa484, 0xf00aa798], verdict='MATCH', bytes=0,
                   refs_differ=0, refs_unverified=0, data_sections={'__DATA,__data': 'ok'}),
              dict(names=['_sigreturn'], section='__TEXT,__text', range=[788, 1156], image_range=[0xf00aa798, 0xf00aa908], verdict='MATCH', bytes=0,
                   refs_differ=0, refs_unverified=0, data_sections={})]
        g = dict(a=True, commons=[], undefined=['_x'], data_size=89, local_data=[])
        l1 = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = G.want_places()
        self.assertEqual(G.judge(True, True, True, g, l1, pl, fs, True, True, True)['status'], 'supported')
        self.assertEqual(G.judge(True, True, True, g, l1, pl, fs, True, True, False)['status'], 'stderr')
        self.assertEqual(G.judge(True, True, True, dict(g, a=False), l1, pl, fs, True, True, True)['status'], 'gate')
        self.assertEqual(G.judge(True, True, True, g, l1, pl, fs, True, False, True)['status'], 'not supported')
        self.assertEqual(G.judge(True, True, True, g, l1, pl, fs[:1], True, True, True)['status'], 'not supported')
        f2 = [dict(fs[0]), dict(fs[1], verdict='DIFF', bytes=4)]
        self.assertEqual(G.judge(True, True, True, g, l1, pl, f2, True, True, True), dict(status='not supported', supported=False, matched=1))
        self.assertEqual(G.judge(True, True, False, None, None, None, None, True, False, True)['status'], 'compile failed')
        self.assertEqual(G.judge(True, True, True, g, l1, pl, fs, False, True, True)['status'], 'invalid')
        self.assertNotIn('unix_signal', G.FBM.U)

    def test_original(self):
        self.assertTrue(G.original_ok(self.O))
        t = self.O.img.read(G.T0, G.T1 - G.T0)
        self.assertEqual(G.switch_words(t, G.T0), [0xf00aa730 if s in (4, 7, 8, 10, 11) else 0xf00aa750 for s in range(4, 12)])
        save = G.STRINGS
        try:
            G.STRINGS = [(save[0][0], save[0][1][:-2] + b'X\0'), save[1]]
            self.assertFalse(G.original_ok(self.O))
        finally:
            G.STRINGS = save
        save = G.ZEROS
        try:
            G.ZEROS = [(0xf011bff0, 0xf011bff8)]
            self.assertFalse(G.original_ok(self.O))
        finally:
            G.ZEROS = save
        self.assertTrue(G.original_ok(self.O))


if __name__ == '__main__':
    unittest.main(verbosity=2)
