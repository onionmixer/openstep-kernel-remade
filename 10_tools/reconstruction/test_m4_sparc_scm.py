#!/usr/bin/env python3
"""test_m4_sparc_scm.py -- plan 976: tests of m4_sparc_scm.py (pure parts and the original facts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_scm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def fake_ob(unit, text=None, data=None, extra=None, relocs=None, talign=2, dalign=3):
    u = X.U[unit]
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else sum(s for n, a, s in u['funcs']), flags=0,
                 align=talign, nreloc=len(relocs or []), relocs=list(relocs or [])),
            dict(index=2, segname='__DATA', sectname='__data', size=data if data is not None else u['data'][1][0], flags=0, align=dalign,
                 nreloc=0, relocs=[])]
    if extra:
        secs.append(extra)
    syms = [dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in fake_syms(unit)]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=syms)


def fake_syms(unit):
    u = X.U[unit]
    a0 = u['funcs'][0][1]
    return [(n, 'SECT', '__text', n not in u['local_text'], a - a0) for n, a, sz in u['funcs']] + list(u['data_defs'])


IMG = {'_scsi_slave', '_pkt_transport', '_scsi_ifgetcap'}


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual([sum(s for n, a, s in X.U[u]['funcs']) for u in X.U], [140, 32])
        for u in X.U:
            f = X.U[u]['funcs']
            self.assertTrue(all(f[k][1] + f[k][2] == f[k + 1][1] for k in range(len(f) - 1)))
            (ln, la, ls), (rn, ra) = X.U[u]['neighbours']
            self.assertEqual((la + ls, ra), (f[0][1], f[-1][1] + f[-1][2]))
            c = X.U[u]['content']
            self.assertEqual((len(c), c[0][0], len(c[0][1]), X.U[u]['data'][1]), (1, 0, X.U[u]['data'][1][0], X.U[u]['data'][1]))
            self.assertEqual(X.U[u]['orig_data_len'], 40)
            self.assertEqual(X.U[u]['data_defs'], [('_sccsid', 'SECT', '__data', False, 0)])
        self.assertEqual(X.U['scsi_control']['funcs'][-1][1] + X.U['scsi_control']['funcs'][-1][2], 0xf00b872c)
        self.assertEqual((X.U['scsi_control']['data'][0], X.U['scsi_transport']['data'][0]), (0xf011f1b0, 0xf011f9c8))

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual(len(runs), 4)
        for j, (unit, key) in enumerate((('scsi_control', 'C1'), ('scsi_transport', 'T1'))):
            c = runs[2 * j + 1].split()
            self.assertEqual(len(c), len(x))
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                             ('sparc', '-O2', 'src/src/bsd/dev/sparc/%s.c' % unit, 'stage/P976p01__%s__%s.o' % (key, unit)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/bsd/dev/sparc/%s.c' % unit]))
        self.assertEqual(exps, ['EXPECT P976p01__C1__scsi_control.o', 'EXPECT P976p01__T1__scsi_transport.o'])
        for bad in ('00', '09'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)
        with self.assertRaises(AssertionError):
            X.commands_from(g.replace(' -c src/src/machdep/i386/machdep.c ', ' -c src/src/machdep/i386/machdepX.c '), '01')

    def test_gates(self):
        for unit in X.U:
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, IMG)
            self.assertTrue(X.gate_ok(g), (unit, g))
            self.assertEqual((g['commons'], g['undefined']), ([], []))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, text=8), fake_syms(unit), unit, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, data=40), fake_syms(unit), unit, IMG)))          # the padded size
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, extra=dict(index=3, segname='__DATA', sectname='__bss', size=4, flags=1, align=2,
                                                                         nreloc=0, relocs=[])), fake_syms(unit), unit, IMG)))
            r = [dict(scattered=False, address=4, symbolnum=1, pcrel=1, length=2, extern=1, type=0)]
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, relocs=r), fake_syms(unit), unit, IMG)))         # a relocation
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_x', 'UNDF', None, True, 0)], unit, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_scsi_slave', 'COMMON', None, True, 4)], unit, IMG)))
            s = fake_syms(unit)
            s[0] = (s[0][0], 'SECT', '__text', not s[0][3], 0)                  # binding flipped
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), s, unit, IMG)))
            s = [x for x in fake_syms(unit) if x[0] != '_sccsid'] + [('_sccsid', 'SECT', '__data', True, 0)]   # sccsid made external
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), s, unit, IMG)))
            s = [x for x in fake_syms(unit) if x[0] != '_sccsid'] + [('_sccsid', 'SECT', '__data', False, 4)]
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), s, unit, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit), unit, IMG | {'_sccsid'})))        # local name = image name
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, dalign=5), fake_syms(unit), unit, IMG)))           # 32-byte data alignment (no pin is a multiple of 32)
        self.assertFalse(X.gate_ok(X.gates(fake_ob('scsi_transport', talign=3), fake_syms('scsi_transport'), 'scsi_transport', IMG)))   # 0xf00b949c % 8
        self.assertTrue(X.gate_ok(X.gates(fake_ob('scsi_control', talign=3), fake_syms('scsi_control'), 'scsi_control', IMG)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob('scsi_transport', dalign=4), fake_syms('scsi_transport'), 'scsi_transport', IMG)))  # 0xf011f9c8 % 16 = 8

    def test_data_check(self):
        for unit in X.U:
            n = X.U[unit]['orig_data_len']
            s = X.U[unit]['content'][0][1]
            orig = s + bytes(n - len(s))
            r = X.data_check(unit, s, orig)
            self.assertTrue(r['ok'] and r['uncovered'] == n - len(s) and r['uncovered_zero'], unit)
            self.assertTrue(X.data_check(unit, orig, orig)['ok'])
            self.assertFalse(X.data_check(unit, s, orig[:-1] + b'\x07')['ok'])                 # non-zero uncovered tail
            self.assertFalse(X.data_check(unit, s[:-2], orig)['ok'])
            bad = bytearray(s); bad[5] ^= 1
            self.assertFalse(X.data_check(unit, bytes(bad), bytes(bad) + bytes(n - len(s)))['ok'])   # content
            self.assertFalse(X.data_check(unit, None, orig)['ok'])

    def _functions(self, unit):
        u = X.U[unit]
        a0 = u['funcs'][0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s], verdict='MATCH', bytes=0,
                     refs_differ=0, refs_unverified=0) for n, a, s in u['funcs']]

    def test_judge(self):
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        for unit in X.U:
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, IMG)
            f = self._functions(unit)
            pl = X.want_places(unit)
            self.assertTrue(X.judge(True, True, True, g, ok, pl, f, unit, True, True, True)['supported'])
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f, unit, True, True, False)['supported'])      # stderr
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f, unit, True, True, None)['supported'])
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f, unit, True, False, True)['supported'])      # data
            self.assertEqual(X.judge(True, True, True, g, ok, pl, f, unit, False, True, True)['status'], 'invalid')
            self.assertEqual(X.judge(True, False, False, g, ok, pl, f, unit, True, True, True)['status'], 'preprocess failed')
            self.assertEqual(X.judge(True, True, False, None, None, None, None, unit, True, False, True)['status'], 'compile failed')
            f2 = copy.deepcopy(f); f2[0]['bytes'] = 4
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f2, unit, True, True, True)['supported'])
            f3 = copy.deepcopy(f); f3[-1]['refs_unverified'] = 1
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f3, unit, True, True, True)['supported'])
            self.assertFalse(X.judge(True, True, True, g, dict(verdict='OBJECT_MATCH', reasons=['x']), pl, f, unit, True, True, True)['supported'])
            pl2 = dict(pl); pl2['__DATA,__data'] = hex(int(pl['__DATA,__data'], 16) + 8)
            self.assertFalse(X.judge(True, True, True, g, ok, pl2, f, unit, True, True, True)['supported'])
            g2 = copy.deepcopy(g); g2['no_relocations'] = False
            self.assertEqual(X.judge(True, True, True, g2, ok, pl, f, unit, True, True, True)['status'], 'gate')

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        saved = copy.deepcopy(X.U)
        try:
            X.U['scsi_transport']['before'] = bytes(8)
            self.assertFalse(X.original_ok(O))
            X.U.clear(); X.U.update(copy.deepcopy(saved))
            X.U['scsi_control']['neighbours'] = (('_scsi_slave', 0xf00b8454, 584), ('_scsi_resalloc', 0xf00b872c))
            self.assertFalse(X.original_ok(O))
            X.U.clear(); X.U.update(copy.deepcopy(saved))
            X.U['scsi_control']['content'] = [(0, b'@(#)scsi_control.c 1.3 89/03/24 SMI\0')]        # another version string
            self.assertFalse(X.original_ok(O))
        finally:
            X.U.clear(); X.U.update(saved)
        self.assertTrue(X.original_ok(O))

    def test_base(self):
        self.assertEqual(X.base_sha(), X.BASE_SHA)
        self.assertEqual(len(X.base_check()), 908)


if __name__ == '__main__':
    unittest.main(verbosity=2)
