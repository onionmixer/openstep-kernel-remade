#!/usr/bin/env python3
"""test_m4_sparc_rdm.py -- plan 980: tests of m4_sparc_rdm.py (pure parts and the original facts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_rdm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMG = {'_scsi_resalloc', '_scsi_chkdma', '_panic', '_scsi_spl'}
ORIG = {'_scsi_resalloc', '_scsi_chkdma', '_scsi_spl', '_dvmamap'}
RA = list(range(0, 92, 4)) + [472] + list(range(476, 512, 4))


def fake_syms(unit, static_ext=False):
    u = X.U[unit]
    a0 = u['funcs'][0][1]
    s = [(n, 'SECT', '__text', (n not in u['local_text']) or static_ext, a - a0) for n, a, sz in u['funcs']]
    return s + list(X.DATA_DEFS) + list(X.BSS_DEFS) + [('_panic', 'UNDF', None, True, 0), ('_scsi_spl', 'COMMON', None, True, 4)]


def drel(addrs):
    return [dict(scattered=False, address=a, symbolnum=2, pcrel=0, length=2, extern=0, type=0) for a in addrs]


def fake_ob(unit, text=None, data=778, drelocs=None, talign=2, dalign=3, balign=2, bss=108, extra=None, syms=None):
    u = X.U[unit]
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else sum(s for n, a, s in u['funcs']), flags=0,
                 align=talign, nreloc=1, relocs=[dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=6)]),
            dict(index=2, segname='__DATA', sectname='__data', size=data, flags=0, align=dalign,
                 nreloc=len(drel(RA) if drelocs is None else drelocs), relocs=drel(RA) if drelocs is None else drelocs),
            dict(index=3, segname='__DATA', sectname='__bss', size=bss, flags=1, align=balign, nreloc=0, relocs=[])]
    if extra:
        secs.append(extra)
    s = [dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(unit))]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=s)


R1 = '/* head */\nint x;\n\nstatic int\nhelp(q)\n{\n\treturn q;\n}\n\nint\nscsi_chkdma(p, n)\n{\n\tif (n) {\n\t\treturn 1;\n\t}\n\treturn 0;\n}\n'


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual([sum(s for n, a, s in X.U[u]['funcs']) for u in X.U], [2012, 1936])
        self.assertEqual([len(X.U[u]['funcs']) for u in X.U], [15, 14])
        for u in X.U:
            f = X.U[u]['funcs']
            self.assertTrue(all(f[k][1] + f[k][2] == f[k + 1][1] for k in range(len(f) - 1)))
            (ln, la, ls), (rn, ra) = X.U[u]['neighbours']
            self.assertEqual((la + ls, ra), (f[0][1], f[-1][1] + f[-1][2]))
            self.assertTrue(all(n in [x[0] for x in f] for n in X.U[u]['local_text']))
        self.assertEqual(X.U['scsi_resource']['funcs'][:14], X.U['scsi_resource0']['funcs'])
        self.assertEqual(X.U['scsi_resource0']['neighbours'][1], ('_scsi_chkdma', 0xf00b8ebc))
        self.assertEqual([(n, a) for n, a, s in X.FUNCS1 if n in X.LOCAL_TEXT], [('_scsi_dma_callback', 0xf00b8d20), ('_scsi_cbq_add', 0xf00b8e1c),
                                                                                ('_scsi_cbq_remove', 0xf00b8e84)])
        self.assertEqual(len(X.STRINGS), 37)
        self.assertEqual(X.STRINGS[-1][0] + len(X.STRINGS[-1][1]), 778)
        self.assertEqual(X.RELOC_ADDRS, RA)
        self.assertEqual(len(RA), 33)
        self.assertTrue(set(X.BSS_USERS) <= {n for n, a, s in X.FUNCS1[:14]})
        self.assertEqual(sorted(x[4] for x in X.BSS_DEFS), [0, 4, 56])
        self.assertEqual(X.BSS, (0xf013179c, 0xf0131808 - 0xf013179c))

    def test_r0(self):
        r0 = X.r0_from_r1(R1)
        self.assertEqual(r0, '/* head */\nint x;\n\nstatic int\nhelp(q)\n{\n\treturn q;\n}\n')
        with self.assertRaises(AssertionError):
            X.r0_from_r1(R1.replace('int x;', 'int x; /* scsi_chkdma */'))          # named elsewhere
        with self.assertRaises(AssertionError):
            X.r0_from_r1(R1 + '\nint\nscsi_chkdma(d)\n{\n}\n')                       # twice
        with self.assertRaises(AssertionError):
            X.r0_from_r1(R1.replace('\nint\nscsi_chkdma(', '\nstatic int\nscsi_chkdma('))
        with self.assertRaises(AssertionError):
            X.r0_from_r1(R1.replace('}\n\nint\nscsi_chkdma', '}\nint\nscsi_chkdma'))   # no blank line before

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual(len(runs), 4)
        for j, (unit, key) in enumerate((('scsi_resource', 'R1'), ('scsi_resource0', 'R0'))):
            c = runs[2 * j + 1].split()
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                             ('sparc', '-O2', 'src/src/bsd/dev/sparc/%s.c' % unit, 'stage/P980p01__%s__%s.o' % (key, unit)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/bsd/dev/sparc/%s.c' % unit]))
        self.assertEqual(exps, ['EXPECT P980p01__R1__scsi_resource.o', 'EXPECT P980p01__R0__scsi_resource0.o'])
        for bad in ('00', '09'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_gates(self):
        for unit in X.U:
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG)
            self.assertTrue(X.gate_ok(g), (unit, g))
            self.assertEqual((g['commons'], g['undefined']), (['_scsi_spl'], ['_panic']))
            for d in (780, 784):
                self.assertTrue(X.gate_ok(X.gates(fake_ob(unit, data=d), fake_syms(unit), unit, ORIG, IMG)), d)
            for d in (777, 779, 788):
                self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, data=d), fake_syms(unit), unit, ORIG, IMG)), d)
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, text=2000), fake_syms(unit), unit, ORIG, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, bss=112), fake_syms(unit), unit, ORIG, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, drelocs=drel(RA[:-1])), fake_syms(unit), unit, ORIG, IMG)))      # 32 relocations
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, drelocs=drel(RA[:-1] + [512])), fake_syms(unit), unit, ORIG, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, drelocs=[]), fake_syms(unit), unit, ORIG, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, extra=dict(index=4, segname='__DATA', sectname='__const', size=4, flags=0, align=2,
                                                                         nreloc=0, relocs=[])), fake_syms(unit), unit, ORIG, IMG)))
            s = fake_syms(unit, static_ext=True)
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, syms=s), s, unit, ORIG, IMG)))                            # statics made external
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG | {'_scsi_cbq_add'})))  # static = image name
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG | {'_scsi_pkt_wanted'})))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_x', 'COMMON', None, True, 4)], unit, ORIG, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_y', 'UNDF', None, True, 4)], unit, ORIG, IMG)))
            s = [x for x in fake_syms(unit) if x[0] != '_scsi_pkt_wanted'] + [('_scsi_pkt_wanted', 'SECT', '__data', False, 720)]
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, syms=s), s, unit, ORIG, IMG)))                            # local word elsewhere
            s = [x for x in fake_syms(unit) if x[0] != '_scsi_dma_cbq'] + [('_scsi_dma_cbq', 'SECT', '__bss', False, 4)]
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, syms=s), s, unit, ORIG, IMG)))                            # bss order
            s = [x for x in fake_syms(unit) if x[0] != '_scsi_pkt_freelist']
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, syms=s), s, unit, ORIG, IMG)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, talign=3), fake_syms(unit), unit, ORIG, IMG)))         # 0xf00b872c % 8 = 4
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, dalign=4), fake_syms(unit), unit, ORIG, IMG)))         # 0xf011f1d8 % 16 = 8
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, balign=3), fake_syms(unit), unit, ORIG, IMG)))         # 0xf013179c % 8 = 4
        s = fake_syms('scsi_resource')
        self.assertFalse(X.gate_ok(X.gates(fake_ob('scsi_resource0', syms=s), s, 'scsi_resource0', ORIG, IMG)))    # R1 symbols in R0

    def test_no_extern_to_local(self):
        unit = 'scsi_resource'
        ob = fake_ob(unit)
        lidx = [i for i, y in enumerate(ob['symbols']) if y['kind'] == 'SECT' and not y['ext']]
        ob['sections'][0]['relocs'].append(dict(scattered=False, address=12, symbolnum=lidx[0], pcrel=1, length=2, extern=1, type=6))
        self.assertFalse(X.gate_ok(X.gates(ob, fake_syms(unit), unit, ORIG, IMG)))

    def _orig(self):
        import m5_sparc_probe as P
        return P.OrigImg('sparc').img.read(X.DATA, 784)

    def _masked(self, o, n):
        b = bytearray(o[:n])
        for a in RA:
            b[a:a + 4] = bytes(4)                     # object relocation fields hold section offsets, not the image addresses
        return bytes(b)

    def test_data_check(self):
        o = self._orig()
        l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=33)
        for n in (778, 780, 784):
            r = X.data_check_s(self._masked(o, n), drel(RA), o, l1)
            self.assertTrue(r['ok'], (n, r))
            self.assertEqual(r['uncovered'], 784 - n)
        for n in (777, 776):
            self.assertFalse(X.data_check_s(self._masked(o, n), drel(RA), o, l1)['ok'], n)
        b = bytearray(self._masked(o, 778)); b[716] = 1
        self.assertFalse(X.data_check_s(bytes(b), drel(RA), o, l1)['ok'])                 # the local word
        b = bytearray(self._masked(o, 778)); b[449] ^= 1
        self.assertFalse(X.data_check_s(bytes(b), drel(RA), o, l1)['ok'])                 # the state_bits string
        b = bytearray(self._masked(o, 778)); b[121] ^= 0x20
        self.assertFalse(X.data_check_s(bytes(b), drel(RA), o, l1)['ok'])                 # a 3-byte string ('BOT')
        self.assertFalse(X.data_check_s(self._masked(o, 778), drel(RA), o, None)['ok'])
        self.assertFalse(X.data_check_s(self._masked(o, 778), drel(RA), o, dict(l1, references=32))['ok'])
        self.assertFalse(X.data_check_s(self._masked(o, 778), drel(RA), o, dict(l1, refs_differ=1))['ok'])
        self.assertFalse(X.data_check_s(self._masked(o, 778), drel(RA[:-1]), o, dict(l1, references=32))['ok'])   # 32 relocations
        self.assertFalse(X.data_check_s(self._masked(o, 778), drel(RA[:-1] + [96]), o, l1)['ok'])                  # one inside a string
        self.assertFalse(X.data_check_s(self._masked(o, 778), drel(RA), o[:778], l1)['ok'])                        # original not 784 B
        self.assertFalse(X.data_check_s(None, [], o, l1)['ok'])

    def _functions(self, unit, bss=False):
        u = X.U[unit]
        a0 = u['funcs'][0][1]
        f = []
        for n, a, s in u['funcs']:
            ds = {'__DATA,__data': 'ok'} if n in ('_scsi_resalloc', '_scsi_rinit', '_scsi_std_pktalloc', '_scsi_std_pktfree') else {}
            if n in X.BSS_USERS:
                ds['__DATA,__bss'] = 'unverified' if bss else 'ok'
            f.append(dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s],
                          verdict='MATCH_UNVERIFIED' if bss and n in X.BSS_USERS else 'MATCH', bytes=0, refs_differ=0, refs_unverified=0,
                          data_sections=ds))
        return f

    def test_judge(self):
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        nm = dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified'])
        for unit in X.U:
            g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG)
            f = self._functions(unit)
            fb = self._functions(unit, bss=True)
            pl = X.want_places(unit)
            self.assertEqual(sorted(pl), ['__DATA,__bss', '__DATA,__data', '__TEXT,__text'])
            self.assertTrue(X.judge(True, True, True, g, ok, pl, f, unit, True, True, True, 6)['supported'])
            r = X.judge(True, True, True, g, nm, pl, fb, unit, True, True, True, 6)
            self.assertEqual((r['status'], r['supported'], r['text_data_supported']), ('text and data supported, bss unverified', False, True))
            self.assertFalse(X.judge(True, True, True, g, nm, pl, fb, unit, True, True, False, 6)['text_data_supported'])     # stderr
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f, unit, True, True, False, 6)['supported'])
            self.assertFalse(X.judge(True, True, True, g, nm, pl, fb, unit, True, True, True, 5)['text_data_supported'])      # bss relocs
            self.assertFalse(X.judge(True, True, True, g, nm, pl, fb, unit, True, False, True, 6)['text_data_supported'])     # data
            self.assertFalse(X.judge(True, True, True, g, dict(nm, reasons=nm['reasons'] + ['x']), pl, fb, unit, True, True, True, 6)['text_data_supported'])
            f4 = copy.deepcopy(fb); f4[0]['data_sections']['__DATA,__bss'] = 'unverified'; f4[0]['verdict'] = 'MATCH_UNVERIFIED'   # a 7th user
            self.assertFalse(X.judge(True, True, True, g, nm, pl, f4, unit, True, True, True, 7)['text_data_supported'])
            f5 = copy.deepcopy(fb); f5[5]['data_sections']['__DATA,__data'] = 'unverified'
            self.assertFalse(X.judge(True, True, True, g, nm, pl, f5, unit, True, True, True, 6)['text_data_supported'])
            self.assertEqual(X.judge(True, True, True, g, ok, pl, f, unit, False, True, True, 6)['status'], 'invalid')
            self.assertEqual(X.judge(True, False, False, g, ok, pl, f, unit, True, True, True, 6)['status'], 'preprocess failed')
            f2 = copy.deepcopy(f); f2[-1]['refs_differ'] = 1
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f2, unit, True, True, True, 6)['supported'])
            f3 = copy.deepcopy(f); f3[10]['names'] = ['_other']                                 # the callback under another name
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f3, unit, True, True, True, 6)['supported'])
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f[:-1], unit, True, True, True, 6)['supported'])
            pl2 = dict(pl); pl2['__DATA,__bss'] = hex(X.BSS[0] + 4)
            self.assertFalse(X.judge(True, True, True, g, ok, pl2, f, unit, True, True, True, 6)['supported'])
        self.assertEqual(self._functions('scsi_resource')[10]['range'], [0xf00b8d20 - 0xf00b872c, 0xf00b8d20 - 0xf00b872c + 168])

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        saved = (copy.deepcopy(X.U), list(X.STRINGS), list(X.RELOC_ADDRS))
        try:
            X.U['scsi_resource0']['neighbours'] = (X.LEFT, ('_scsi_poll', 0xf00b8f08))
            self.assertFalse(X.original_ok(O))
            X.U.clear(); X.U.update(copy.deepcopy(saved[0]))
            X.U['scsi_resource']['local_text'] = X.LOCAL_TEXT[:2]          # a static has no symbol in the original
            self.assertFalse(X.original_ok(O))
            X.U.clear(); X.U.update(copy.deepcopy(saved[0]))
            X.STRINGS[1] = (120, b'BOT \0')
            self.assertFalse(X.original_ok(O))
            X.STRINGS[:] = saved[1]
            del X.STRINGS[23]                                               # without the state_bits string its bytes are not zero
            self.assertFalse(X.original_ok(O))
            X.STRINGS[:] = saved[1]
            X.RELOC_ADDRS[:] = saved[2][:-1]
            self.assertFalse(X.original_ok(O))
        finally:
            X.U.clear(); X.U.update(saved[0]); X.STRINGS[:] = saved[1]; X.RELOC_ADDRS[:] = saved[2]
        self.assertTrue(X.original_ok(O))

    def test_base(self):
        self.assertEqual(X.base_sha(), X.BASE_SHA)
        self.assertEqual(len(X.base_check()), 911)


if __name__ == '__main__':
    unittest.main(verbosity=2)
