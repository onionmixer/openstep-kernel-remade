#!/usr/bin/env python3
"""test_m4_sparc_kdpm.py -- plan 993: tests of m4_sparc_kdpm.py (pure parts and the original checks; expectations rebuilt here, negative cases)."""
import sys, os, unittest, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_kdpm as K
import m4_sparc_fbm as FBM
import m5_sparc_probe as P

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)
        cls.O = P.OrigImg('sparc')

    def test_constants(self):
        self.assertEqual(len(K.FUNCS), 16)
        self.assertEqual(sum(s for n, a, s in K.FUNCS), K.T1 - K.T0)
        self.assertEqual(sum(s for n, a, s in K.FUNCS), 1348)
        for (n, a, s), (n2, a2, s2) in zip(K.FUNCS, K.FUNCS[1:]):
            self.assertEqual(a + s, a2, n)
        self.assertEqual([n for n, a, s in K.FUNCS if n in K.LOCAL_TEXT], ['_kdp_getstate', '_kdp_setstate'])
        self.assertEqual(K.LEFT[1] + K.LEFT[2], K.T0)
        self.assertEqual(K.RIGHT[1], K.T1)
        self.assertEqual(K.DATA + K.ORIG_DATA_LEN, K.DRIGHT[1])
        self.assertEqual(K.DATA_SIZES, (25, 26, 27, 28, 29, 30, 31, 32))
        self.assertEqual(K.STRINGS[-1][0] + len(K.STRINGS[-1][1]), 25)
        self.assertEqual(K.CONST, (0xf00f4fc8 - 352, 76 + 4 + 272))
        self.assertEqual(K.BSS, (0xf0131468 - 512, 512))
        self.assertEqual((K.G1X_SHA, K.X86_SRC, K.X86_OUT), (FBM.G1X_SHA, FBM.X86_SRC, FBM.X86_OUT))
        self.assertEqual(K.want_places(), {'__TEXT,__text': '0xf0094288', '__TEXT,__const': '0xf00f4e68', '__DATA,__data': '0xf0112880',
                                           '__DATA,__bss': '0xf0131268'})

    def test_base_pin(self):
        r = json.load(open(K.REC992[0]))
        self.assertTrue(K.sha(K.REC992[0]).startswith(K.REC992[1]))
        self.assertEqual(r['inputs'][K.BASE + '.manifest.json'], K.BASE_SHA)
        self.assertEqual(K.sha(K.BASE + '.manifest.json'), K.BASE_SHA)
        self.assertEqual(K.sha(K.FP_BASE), r['inputs'][K.FP_BASE])
        self.assertEqual(len(K.base_check()), 919)

    def test_commands(self):
        runs, exps = K.commands('01')
        self.assertEqual(len(runs), 2)
        self.assertEqual(exps, ['EXPECT P993p01__K__kdp.o'])
        self.assertTrue(runs[0].endswith(' -M src/src/machdep/sparc/kdp_machdep.c'))
        self.assertTrue(runs[1].endswith(' -c src/src/machdep/sparc/kdp_machdep.c -o stage/P993p01__K__kdp.o'))
        for f in ('-arch sparc', '-fwritable-strings', '-O2', '-g', '-fno-omit-frame-pointer'):
            self.assertIn(' %s ' % f, ' %s ' % runs[1])
        self.assertFalse([w for w in runs[1].split() if w.startswith('-W')])
        self.assertEqual(K.outputs_map(exps), {1: 'P993p01__K__kdp.o'})
        with self.assertRaises(AssertionError):
            K.vid('13')
        with self.assertRaises(AssertionError):
            K.vid('1')

    def test_bss_name(self):
        for n in ('_rdpPrintfBuf', '_rdpPrintfBuf.3', '_rdpPrintfBuf.22'):
            self.assertTrue(K.BSS_NAME.match(n), n)
        for n in ('rdpPrintfBuf', '_rdpPrintfBuf.', '_rdpPrintfBuf.x', '_buf.22', '_rdpPrintfBuf.2x'):
            self.assertFalse(K.BSS_NAME.match(n), n)

    def _l1(self, n=0):
        return dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=n)

    def test_data_check(self):
        orig = self.O.img.read(K.DATA, K.ORIG_DATA_LEN)
        for n in range(20, 34):
            db = (orig + b'\0\0')[:n]
            self.assertEqual(K.data_check_k(db, [], orig, self._l1())['ok'], n in K.DATA_SIZES, n)
        bad = bytearray(orig[:25]); bad[3] ^= 1
        self.assertFalse(K.data_check_k(bytes(bad), [], orig, self._l1())['ok'])
        bad = bytearray(orig[:25]); bad[16] = 0x41                                # the first empty string not empty
        self.assertFalse(K.data_check_k(bytes(bad), [], orig, self._l1())['ok'])
        self.assertFalse(K.data_check_k(orig[:25], [dict(type=0, length=2, pcrel=False, address=0)], orig, self._l1(1))['ok'])
        self.assertFalse(K.data_check_k(orig[:25], [], orig, dict(self._l1(), byte_differences=1))['ok'])
        self.assertFalse(K.data_check_k(orig[:25], [], orig, None)['ok'])
        self.assertFalse(K.data_check_k(None, [], orig, self._l1())['ok'])
        self.assertFalse(K.data_check_k(orig[:25], [], orig[:31], self._l1())['ok'])

    def test_const_check(self):
        orig = self.O.img.read(K.CONST[0], K.CONST[1])
        self.assertTrue(K.const_check(orig, [], orig, self._l1())['ok'])
        self.assertFalse(K.const_check(orig[:348], [], orig, self._l1())['ok'])
        self.assertFalse(K.const_check(orig + b'\0', [], orig, self._l1())['ok'])
        bad = bytearray(orig); bad[100] = 1
        self.assertFalse(K.const_check(bytes(bad), [], orig, self._l1())['ok'])
        self.assertFalse(K.const_check(orig, [dict(type=0, length=2, pcrel=False, address=0)], orig, self._l1(1))['ok'])
        self.assertFalse(K.const_check(orig, [], orig, dict(self._l1(), refs_unverified=1))['ok'])

    def _functions(self):
        a0 = K.FUNCS[0][1]
        fs = [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s], verdict='MATCH', bytes=0,
                   refs_differ=0, refs_unverified=0, data_sections={}) for n, a, s in K.FUNCS]
        fs[0] = dict(fs[0], verdict='MATCH_UNVERIFIED', data_sections={'__DATA,__bss': 'unverified'})
        fs[3] = dict(fs[3], data_sections={'__TEXT,__const': 'ok'})
        fs.append(dict(names=[K.PSEUDO], section='__TEXT,__const', range=[0, 352], image_range=[K.CONST[0], K.CONST[0] + 352], verdict='MATCH',
                       bytes=0, refs_differ=0, refs_unverified=0, data_sections={}))
        return fs

    def test_judge(self):
        g = dict(a=True, commons=[], undefined=['_x'], data_size=25)
        l1b = dict(verdict='NOT_MATCH', reasons=list(K.BSS_ONLY))
        pl = K.want_places()
        fs = self._functions()
        args = lambda **k: dict(dict(run_ok=True, dep_ok=True, compiled=True, g=g, l1=l1b, placements=pl, functions=fs, global_ok=True, data_ok=True,
                                     const_ok=True, stderr_empty=True, bss_relocs=2), **k)
        J = lambda **k: K.judge(**args(**k))['status']
        self.assertEqual(J(), K.STATUS_BSS)
        self.assertEqual(J(l1=dict(verdict='OBJECT_MATCH', reasons=[]), functions=[dict(f, verdict='MATCH', data_sections={}) for f in fs]), 'supported')
        self.assertEqual(J(stderr_empty=False), 'not supported')
        self.assertEqual(J(const_ok=False), 'not supported')
        self.assertEqual(J(data_ok=False), 'not supported')
        self.assertEqual(J(bss_relocs=0), 'not supported')
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified', '__TEXT,__text: 0 refs differ, 1 unverified'])), 'not supported')
        self.assertEqual(J(functions=fs[:-1]), 'not supported')                         # the const pseudo function missing
        self.assertEqual(J(functions=fs[:5] + fs[6:]), 'not supported')                 # a text function missing
        f2 = list(fs); f2[5] = dict(f2[5], verdict='MATCH_UNVERIFIED', data_sections={'__DATA,__bss': 'unverified'})
        self.assertEqual(J(functions=f2), 'not supported')                              # a second bss user
        f2 = list(fs); f2[7] = dict(f2[7], verdict='DIFF', bytes=4)
        self.assertEqual(J(functions=f2), 'not supported')
        f2 = list(fs); f2[-1] = dict(f2[-1], verdict='DIFF', bytes=1)
        self.assertEqual(J(functions=f2), 'not supported')
        self.assertEqual(J(placements=dict(pl, **{'__TEXT,__const': '0xf00f4e70'})), 'not supported')
        self.assertEqual(J(g=dict(g, a=False)), 'gate')
        self.assertEqual(J(global_ok=False), 'invalid')
        self.assertEqual(J(dep_ok=False), 'preprocess failed')
        self.assertEqual(K.judge(True, True, False, None, None, None, None, True, False, False, True, 0)['status'], 'compile failed')

    def test_original(self):
        self.assertTrue(K.original_ok(self.O))
        for name, val in (('STRINGS', [(0, b'kdp panic: %s\n\x00'), (16, b'X\x00')]), ('CONST', (0xf00f4e60, 352)),
                          ('LEFT', ('_vol_check_set_poll', 0xf0094270, 20)), ('BSS', (0xf012f1f0, 16)), ('DRIGHT', ('_fpu_exists', 0xf01128a0))):
            save = getattr(K, name)
            try:
                setattr(K, name, val)
                self.assertFalse(K.original_ok(self.O), name)
            finally:
                setattr(K, name, save)
        save = K.LOCAL_TEXT
        try:
            K.LOCAL_TEXT = ['_kdp_getstate']
            self.assertFalse(K.original_ok(self.O))
        finally:
            K.LOCAL_TEXT = save
        self.assertTrue(K.original_ok(self.O))


if __name__ == '__main__':
    unittest.main(verbosity=2)
