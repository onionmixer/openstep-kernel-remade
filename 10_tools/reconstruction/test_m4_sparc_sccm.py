#!/usr/bin/env python3
"""test_m4_sparc_sccm.py -- plan 978: tests of m4_sparc_sccm.py (pure parts and the original facts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_sccm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMG = {'_scsi_add_device', '_scsa_config', '_scsi_config', '_scsi_slave', '_printf'}
ORIG = {'_scsi_add_device', '_scsa_config', '_scsi_config', '_scsi_slave', '_scsi_spl', '_iopbmap'}


def fake_syms(unit, helper_ext=False):
    u = X.U[unit]
    a0 = u['funcs'][0][1]
    s = [(n, 'SECT', '__text', (n not in u['local_text']) or helper_ext, a - a0) for n, a, sz in u['funcs']]
    return s + list(X.DATA_DEFS) + [('_printf', 'UNDF', None, True, 0), ('_scsi_spl', 'COMMON', None, True, 4)]


def fake_ob(unit, text=None, data=95, drelocs=None, talign=2, dalign=3, extra=None):
    u = X.U[unit]
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else sum(s for n, a, s in u['funcs']), flags=0,
                 align=talign, nreloc=1, relocs=[dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=6)]),
            dict(index=2, segname='__DATA', sectname='__data', size=data, flags=0, align=dalign, nreloc=len(drelocs or []), relocs=list(drelocs or []))]
    if extra:
        secs.append(extra)
    syms = [dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in fake_syms(unit)]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=syms)


S1 = '/* head */\nint x;\n\nint\nscsi_config(a)\n{\n\treturn a;\n}\n\nint\nscsi_slave(d, w)\n{\n\tif (w) {\n\t\treturn 1;\n\t}\n\treturn 0;\n}\n'


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual([sum(s for n, a, s in X.U[u]['funcs']) for u in X.U], [1604, 1016])
        for u in X.U:
            f = X.U[u]['funcs']
            self.assertTrue(all(f[k][1] + f[k][2] == f[k + 1][1] for k in range(len(f) - 1)))
            (ln, la, ls), (rn, ra) = X.U[u]['neighbours']
            self.assertEqual((la + ls, ra), (f[0][1], f[-1][1] + f[-1][2]))
        self.assertEqual(X.U['scsi_config']['funcs'][:4], X.U['scsi_config0']['funcs'])
        self.assertEqual(X.U['scsi_config0']['neighbours'][1], ('_scsi_slave', 0xf00b8454))
        self.assertEqual(X.FUNCS1[3][1] - X.FUNCS1[0][1], 488)
        self.assertEqual([o + len(s) for o, s in X.STRINGS], [40, 58, 95])
        self.assertEqual(X.RELOC_ADDRS, [])

    def test_s0(self):
        s0 = X.s0_from_s1(S1)
        self.assertEqual(s0, '/* head */\nint x;\n\nint\nscsi_config(a)\n{\n\treturn a;\n}\n')
        with self.assertRaises(AssertionError):
            X.s0_from_s1(S1.replace('int x;', 'int x; /* scsi_slave */'))          # named elsewhere
        with self.assertRaises(AssertionError):
            X.s0_from_s1(S1 + '\nint\nscsi_slave(d)\n{\n}\n')                       # twice
        with self.assertRaises(AssertionError):
            X.s0_from_s1(S1.replace('\nint\nscsi_slave(', '\nstatic int\nscsi_slave('))
        with self.assertRaises(AssertionError):
            X.s0_from_s1(S1.replace('}\n\nint\nscsi_slave', '}\nint\nscsi_slave'))   # no blank line before

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual(len(runs), 4)
        for j, (unit, key) in enumerate((('scsi_config', 'S1'), ('scsi_config0', 'S0'))):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                             ('sparc', '-O2', 'src/src/bsd/dev/sparc/%s.c' % unit, 'stage/P978p01__%s__%s.o' % (key, unit)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/bsd/dev/sparc/%s.c' % unit]))
        self.assertEqual(exps, ['EXPECT P978p01__S1__scsi_config.o', 'EXPECT P978p01__S0__scsi_config0.o'])
        for bad in ('00', '09'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_gates(self):
        for unit in X.U:
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG)
            self.assertTrue(X.gate_ok(g), (unit, g))
            self.assertEqual((g['commons'], g['undefined']), (['_scsi_spl'], ['_printf']))
            self.assertTrue(X.gate_ok(X.gates(fake_ob(unit, data=96), fake_syms(unit), unit, ORIG, IMG)))
            for d in (94, 97, 100):
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, data=d), fake_syms(unit), unit, ORIG, IMG)), d)
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, text=1600), fake_syms(unit), unit, ORIG, IMG)))
            r = [dict(scattered=False, address=0, symbolnum=1, pcrel=0, length=2, extern=0, type=0)]
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, drelocs=r), fake_syms(unit), unit, ORIG, IMG)))          # a __data relocation
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, extra=dict(index=3, segname='__DATA', sectname='__bss', size=4, flags=1, align=2,
                                                                         nreloc=0, relocs=[])), fake_syms(unit), unit, ORIG, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit, helper_ext=True), unit, ORIG, IMG)))    # helper made external
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG | {X.HELPER})))         # helper = image name
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_x', 'COMMON', None, True, 4)], unit, ORIG, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_y', 'UNDF', None, True, 4)], unit, ORIG, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_z', 'SECT', '__data', False, 12)], unit, ORIG, IMG)))  # local static at 12
            s = [x for x in fake_syms(unit) if x[0] != '_scsi_options'] + [('_scsi_options', 'SECT', '__data', True, 12)]
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), s, unit, ORIG, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, talign=3), fake_syms(unit), unit, ORIG, IMG)))         # 0xf00b805c % 8 = 4
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, dalign=5), fake_syms(unit), unit, ORIG, IMG)))         # 0xf011f150 % 32 = 16
            self.assertTrue(X.gate_ok(X.gates(fake_ob(unit, dalign=4), fake_syms(unit), unit, ORIG, IMG)))          # % 16 = 0
        self.assertFalse(X.gate_ok(X.gates(fake_ob('scsi_config0'), fake_syms('scsi_config'), 'scsi_config0', ORIG, IMG)))   # S1 symbols in S0

    def _orig(self):
        import m5_sparc_probe as P
        return P.OrigImg('sparc').img.read(X.DATA, 96)

    def test_data_check(self):
        o = self._orig()
        l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=0)
        for n in (95, 96):
            r = X.data_check_s(o[:n], [], o, l1)
            self.assertTrue(r['ok'], (n, r))
            self.assertEqual(r['uncovered'], 96 - n)
        for n in (94, 88):
            self.assertFalse(X.data_check_s(o[:n], [], o, l1)['ok'], n)          # size not allowed (and 88 cuts the last string)
        b = bytearray(o[:95]); b[12] = 1
        self.assertFalse(X.data_check_s(bytes(b), [], o, l1)['ok'])                # the gap word
        b = bytearray(o[:95]); b[20] ^= 0x20
        self.assertFalse(X.data_check_s(bytes(b), [], o, l1)['ok'])                # a string byte
        self.assertFalse(X.data_check_s(o[:95], [], o, None)['ok'])                # no L1 data result
        self.assertFalse(X.data_check_s(o[:95], [], o, dict(l1, references=1))['ok'])
        r = [dict(address=0, type=0, length=2, pcrel=0)]
        self.assertFalse(X.data_check_s(o[:95], r, o, dict(l1, references=1))['ok'])   # a relocation where none is expected
        self.assertFalse(X.data_check_s(o[:95], [], o[:95], l1)['ok'])                 # original interval not 96 B
        self.assertFalse(X.data_check_s(None, [], o, l1)['ok'])

    def _functions(self, unit):
        u = X.U[unit]
        a0 = u['funcs'][0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s], verdict='MATCH', bytes=0,
                     refs_differ=0, refs_unverified=0) for n, a, s in u['funcs']]

    def test_judge(self):
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        for unit in X.U:
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG)
            f = self._functions(unit)
            pl = X.want_places(unit)
            self.assertTrue(X.judge(True, True, True, g, ok, pl, f, unit, True, True, True)['supported'])
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f, unit, True, True, False)['supported'])
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f, unit, True, False, True)['supported'])
            self.assertEqual(X.judge(True, True, True, g, ok, pl, f, unit, False, True, True)['status'], 'invalid')
            self.assertEqual(X.judge(True, False, False, g, ok, pl, f, unit, True, True, True)['status'], 'preprocess failed')
            f2 = copy.deepcopy(f); f2[-1]['refs_differ'] = 1
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f2, unit, True, True, True)['supported'])
            f3 = copy.deepcopy(f); f3[3]['names'] = ['_other']                                  # the helper under another name
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f3, unit, True, True, True)['supported'])
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f[:-1], unit, True, True, True)['supported'])
            pl2 = dict(pl); pl2['__DATA,__data'] = hex(X.DATA + 8)
            self.assertFalse(X.judge(True, True, True, g, ok, pl2, f, unit, True, True, True)['supported'])
        self.assertEqual(self._functions('scsi_config')[3]['range'], [488, 1016])

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        saved = (copy.deepcopy(X.U), list(X.STRINGS), list(X.DATA_VALUES))
        try:
            X.U['scsi_config0']['neighbours'] = (X.LEFT, ('_scsi_ifgetcap', 0xf00b86a0))
            self.assertFalse(X.original_ok(O))
            X.U.clear(); X.U.update(copy.deepcopy(saved[0]))
            X.U['scsi_config']['local_text'] = []                       # the helper has no symbol in the original
            self.assertFalse(X.original_ok(O))
            X.U.clear(); X.U.update(copy.deepcopy(saved[0]))
            X.STRINGS[1] = (40, b'make device %s%d\0')
            self.assertFalse(X.original_ok(O))
            X.STRINGS[:] = saved[1]
            X.DATA_VALUES[2] = (8, 0x79)
            self.assertFalse(X.original_ok(O))
        finally:
            X.U.clear(); X.U.update(saved[0]); X.STRINGS[:] = saved[1]; X.DATA_VALUES[:] = saved[2]
        self.assertTrue(X.original_ok(O))

    def test_base(self):
        self.assertEqual(X.base_sha(), X.BASE_SHA)
        self.assertEqual(len(X.base_check()), 910)


if __name__ == '__main__':
    unittest.main(verbosity=2)
