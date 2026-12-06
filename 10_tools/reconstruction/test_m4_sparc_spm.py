#!/usr/bin/env python3
"""test_m4_sparc_spm.py -- plan 982: tests of m4_sparc_spm.py (pure parts and the original facts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_spm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
UNIT = 'scsi_subr'
IMG = {'_scsi_poll', '_pkt_transport', '_sprintf', '_iopbmap'}
ORIG = {'_scsi_poll', '_iopbmap'}
RA = list(range(4, 44, 4)) + list(range(244, 328, 4)) + list(range(632, 704, 4)) + list(range(1068, 1084, 4))


def fake_syms(make_ext=None):
    u = X.U[UNIT]
    a0 = u['funcs'][0][1]
    s = [(n, 'SECT', '__text', n != make_ext, a - a0) for n, a, sz in u['funcs']]
    return s + list(X.DATA_DEFS) + list(X.BSS_DEFS) + [('_sprintf', 'UNDF', None, True, 0), ('_iopbmap', 'COMMON', None, True, 4)]


def drel(addrs):
    return [dict(scattered=False, address=a, symbolnum=2, pcrel=0, length=2, extern=0, type=0) for a in addrs]


def fake_ob(text=None, data=1245, drelocs=None, talign=2, dalign=3, balign=2, bss=64, extra=None, syms=None):
    u = X.U[UNIT]
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else sum(s for n, a, s in u['funcs']), flags=0,
                 align=talign, nreloc=1, relocs=[dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=6)]),
            dict(index=2, segname='__DATA', sectname='__data', size=data, flags=0, align=dalign,
                 nreloc=len(drel(RA) if drelocs is None else drelocs), relocs=drel(RA) if drelocs is None else drelocs),
            dict(index=3, segname='__DATA', sectname='__bss', size=bss, flags=1, align=balign, nreloc=0, relocs=[])]
    if extra:
        secs.append(extra)
    s = [dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms())]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=s)


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_unit(self):
        self.assertEqual(list(X.U), [UNIT])
        f = X.U[UNIT]['funcs']
        self.assertEqual((len(f), sum(s for n, a, s in f)), (13, 0xf00b949c - 0xf00b8f08))
        self.assertTrue(all(f[k][1] + f[k][2] == f[k + 1][1] for k in range(len(f) - 1)))
        (ln, la, ls), (rn, ra) = X.U[UNIT]['neighbours']
        self.assertEqual((ln, rn), ('_scsi_chkdma', '_pkt_transport'))
        self.assertEqual((la + ls, ra), (f[0][1], f[-1][1] + f[-1][2]))
        self.assertEqual(X.LOCAL_TEXT, [])
        self.assertEqual(len(X.STRINGS), 59)
        self.assertEqual(X.STRINGS[-1][0] + len(X.STRINGS[-1][1]), 1245)
        self.assertIn((504, b'ovr\x00'), X.STRINGS)
        self.assertIn((328, b'unexpected_bus_free\x00'), X.STRINGS)
        self.assertIn((608, b'<unkown reason 0x%x>\x00'), X.STRINGS)
        self.assertFalse(any(k <= j < k + len(s) for k, s in X.STRINGS for j in RA + [0, 1, 2, 3]))      # no string over a word
        self.assertEqual(X.RELOC_ADDRS, RA)
        self.assertEqual(len(RA), 53)
        self.assertEqual(X.INIT_WORDS, [(0, bytes.fromhex('0000003c'))])
        self.assertTrue(set(X.BSS_USERS) <= {n for n, a, s in f})
        self.assertEqual(X.BSS, (0xf0131808, 0xf0131848 - 0xf0131808))
        self.assertEqual([x[4] for x in X.BSS_DEFS], [0])
        self.assertEqual(sorted(x[4] for x in X.DATA_DEFS), [0, 4, 244, 632, 1068])
        self.assertTrue(all(not x[3] for x in X.DATA_DEFS + X.BSS_DEFS))
        self.assertEqual(X.ORIG_DATA_DEFS, [])
        self.assertEqual(X.DATA_SIZES, (1245, 1248))

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual(len(runs), 2)
        c = runs[1].split()
        self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
        self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                         ('sparc', '-O2', 'src/src/bsd/dev/sparc/scsi_subr.c', 'stage/P982p01__S__scsi_subr.o'))
        self.assertEqual(runs[0], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/bsd/dev/sparc/scsi_subr.c']))
        self.assertEqual(exps, ['EXPECT P982p01__S__scsi_subr.o'])
        for bad in ('00', '09'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_gates(self):
        g = X.gates(fake_ob(), fake_syms(), UNIT, ORIG, IMG)
        self.assertTrue(X.gate_ok(g), g)
        self.assertEqual((g['commons'], g['undefined']), (['_iopbmap'], ['_sprintf']))
        self.assertTrue(X.gate_ok(X.gates(fake_ob(data=1248), fake_syms(), UNIT, ORIG, IMG)))
        self.assertTrue(X.gate_ok(X.gates(fake_ob(talign=3, dalign=3, balign=3), fake_syms(), UNIT, ORIG, IMG)))   # pins % 8 = 0
        for d in (1244, 1246, 1252):
            self.assertFalse(X.gate_ok(X.gates(fake_ob(data=d), fake_syms(), UNIT, ORIG, IMG)), d)
        self.assertFalse(X.gate_ok(X.gates(fake_ob(text=1424), fake_syms(), UNIT, ORIG, IMG)))
        for b in (60, 68, 0):
            self.assertFalse(X.gate_ok(X.gates(fake_ob(bss=b), fake_syms(), UNIT, ORIG, IMG)), b)
        self.assertFalse(X.gate_ok(X.gates(fake_ob(drelocs=drel(RA[:-1])), fake_syms(), UNIT, ORIG, IMG)))             # 52 relocations
        self.assertFalse(X.gate_ok(X.gates(fake_ob(drelocs=drel(RA[:-1] + [1084])), fake_syms(), UNIT, ORIG, IMG)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob(drelocs=drel([0] + RA)), fake_syms(), UNIT, ORIG, IMG)))           # the word 60 relocated
        self.assertFalse(X.gate_ok(X.gates(fake_ob(drelocs=[]), fake_syms(), UNIT, ORIG, IMG)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob(extra=dict(index=4, segname='__TEXT', sectname='__cstring', size=4, flags=2, align=0,
                                                              nreloc=0, relocs=[])), fake_syms(), UNIT, ORIG, IMG)))
        s = fake_syms(make_ext='_scsi_poll')                                                                         # an external made local
        self.assertFalse(X.gate_ok(X.gates(fake_ob(syms=s), s, UNIT, ORIG, IMG)))
        s = [x for x in fake_syms() if x[0] != '_scsi_name_buf'] + [('_scsi_name_buf', 'SECT', '__bss', True, 0)]       # buffer external
        self.assertFalse(X.gate_ok(X.gates(fake_ob(syms=s), s, UNIT, ORIG, IMG)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), fake_syms(), UNIT, ORIG, IMG | {'_scsi_msg_names'})))         # local = image name
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), fake_syms() + [('_x', 'COMMON', None, True, 4)], UNIT, ORIG, IMG)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), fake_syms() + [('_y', 'UNDF', None, True, 4)], UNIT, ORIG, IMG)))
        s = [x for x in fake_syms() if x[0] != '_scsi_extmsg_names']                                                  # the unused table dropped
        self.assertFalse(X.gate_ok(X.gates(fake_ob(syms=s), s, UNIT, ORIG, IMG)))
        s = [x for x in fake_syms() if x[0] != '_scsi_reason_names'] + [('_scsi_reason_names', 'SECT', '__data', False, 248)]
        self.assertFalse(X.gate_ok(X.gates(fake_ob(syms=s), s, UNIT, ORIG, IMG)))                                     # a table elsewhere
        for k in ('talign', 'dalign', 'balign'):
            self.assertFalse(X.gate_ok(X.gates(fake_ob(**{k: 4}), fake_syms(), UNIT, ORIG, IMG)), k)                  # pins % 16 = 8

    def test_no_extern_to_local(self):
        ob = fake_ob()
        lidx = [i for i, y in enumerate(ob['symbols']) if y['kind'] == 'SECT' and not y['ext']]
        ob['sections'][0]['relocs'].append(dict(scattered=False, address=12, symbolnum=lidx[0], pcrel=1, length=2, extern=1, type=6))
        self.assertFalse(X.gate_ok(X.gates(ob, fake_syms(), UNIT, ORIG, IMG)))

    def _orig(self):
        import m5_sparc_probe as P
        return P.OrigImg('sparc').img.read(X.DATA, 1248)

    def _masked(self, o, n):
        b = bytearray(o[:n])
        for a in RA:
            b[a:a + 4] = bytes(4)
        return bytes(b)

    def test_data_check(self):
        o = self._orig()
        l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=53)
        for n in (1245, 1248):
            r = X.data_check_s(self._masked(o, n), drel(RA), o, l1)
            self.assertTrue(r['ok'], (n, r))
            self.assertEqual(r['uncovered'], 1248 - n)
        for n in (1244, 1240):
            self.assertFalse(X.data_check_s(self._masked(o, n), drel(RA), o, l1)['ok'], n)
        b = bytearray(self._masked(o, 1245)); b[3] = 0x3d
        self.assertFalse(X.data_check_s(bytes(b), drel(RA), o, l1)['ok'])                 # the word 60
        b = bytearray(self._masked(o, 1245)); b[505] ^= 0x20
        self.assertFalse(X.data_check_s(bytes(b), drel(RA), o, l1)['ok'])                 # 'ovr'
        b = bytearray(self._masked(o, 1245)); b[611] ^= 1
        self.assertFalse(X.data_check_s(bytes(b), drel(RA), o, l1)['ok'])                 # the 'unkown' string
        self.assertFalse(X.data_check_s(self._masked(o, 1245), drel(RA), o, None)['ok'])
        self.assertFalse(X.data_check_s(self._masked(o, 1245), drel(RA), o, dict(l1, references=52))['ok'])
        self.assertFalse(X.data_check_s(self._masked(o, 1245), drel(RA), o, dict(l1, refs_unverified=1))['ok'])
        self.assertFalse(X.data_check_s(self._masked(o, 1245), drel(RA[:-1]), o, dict(l1, references=52))['ok'])
        self.assertFalse(X.data_check_s(self._masked(o, 1245), drel(RA[:-1] + [1184]), o, l1)['ok'])                 # inside 'IDENTIFY'
        self.assertFalse(X.data_check_s(self._masked(o, 1245), drel(RA), o[:1245], l1)['ok'])
        self.assertFalse(X.data_check_s(None, [], o, l1)['ok'])

    def _functions(self, bss=False):
        u = X.U[UNIT]
        a0 = u['funcs'][0][1]
        f = []
        for n, a, s in u['funcs']:
            ds = {'__DATA,__data': 'ok'} if n in ('_scsi_poll', '_scsi_dname', '_scsi_rname', '_scsi_mname', '_scsi_cmd_decode') else {}
            if n in X.BSS_USERS:
                ds['__DATA,__bss'] = 'unverified' if bss else 'ok'
            f.append(dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s],
                          verdict='MATCH_UNVERIFIED' if bss and n in X.BSS_USERS else 'MATCH', bytes=0, refs_differ=0, refs_unverified=0,
                          data_sections=ds))
        return f

    def test_judge(self):
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        nm = dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified'])
        g = X.gates(fake_ob(), fake_syms(), UNIT, ORIG, IMG)
        f, fb, pl = self._functions(), self._functions(bss=True), X.want_places(UNIT)
        self.assertEqual(pl, {'__TEXT,__text': '0xf00b8f08', '__DATA,__data': '0xf011f4e8', '__DATA,__bss': '0xf0131808'})
        self.assertTrue(X.judge(True, True, True, g, ok, pl, f, UNIT, True, True, True, 4)['supported'])
        r = X.judge(True, True, True, g, nm, pl, fb, UNIT, True, True, True, 4)
        self.assertEqual((r['status'], r['supported'], r['text_data_supported']), ('text and data supported, bss unverified', False, True))
        self.assertFalse(X.judge(True, True, True, g, nm, pl, fb, UNIT, True, True, False, 4)['text_data_supported'])     # stderr
        self.assertFalse(X.judge(True, True, True, g, nm, pl, fb, UNIT, True, True, True, 3)['text_data_supported'])      # bss relocs
        self.assertFalse(X.judge(True, True, True, g, nm, pl, fb, UNIT, True, False, True, 4)['text_data_supported'])     # data
        self.assertFalse(X.judge(True, True, True, g, dict(nm, reasons=nm['reasons'] + ['x']), pl, fb, UNIT, True, True, True, 4)['text_data_supported'])
        f4 = copy.deepcopy(fb); f4[0]['data_sections']['__DATA,__bss'] = 'unverified'; f4[0]['verdict'] = 'MATCH_UNVERIFIED'   # a 5th user
        self.assertFalse(X.judge(True, True, True, g, nm, pl, f4, UNIT, True, True, True, 5)['text_data_supported'])
        f5 = copy.deepcopy(fb); del f5[-1]['data_sections']['__DATA,__bss']; f5[-1]['verdict'] = 'MATCH'                      # 3 users
        self.assertFalse(X.judge(True, True, True, g, nm, pl, f5, UNIT, True, True, True, 4)['text_data_supported'])
        self.assertEqual(X.judge(True, True, True, g, ok, pl, f, UNIT, False, True, True, 4)['status'], 'invalid')
        self.assertEqual(X.judge(True, False, False, g, ok, pl, f, UNIT, True, True, True, 4)['status'], 'preprocess failed')
        self.assertEqual(X.judge(True, True, False, g, ok, pl, f, UNIT, True, True, True, 4)['status'], 'compile failed')
        f2 = copy.deepcopy(f); f2[6]['bytes'] = 4
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f2, UNIT, True, True, True, 4)['supported'])
        f3 = copy.deepcopy(f); f3[1]['names'] = ['_other']
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f3, UNIT, True, True, True, 4)['supported'])
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f[:-1], UNIT, True, True, True, 4)['supported'])
        pl2 = dict(pl); pl2['__DATA,__bss'] = hex(X.BSS[0] + 8)
        self.assertFalse(X.judge(True, True, True, g, ok, pl2, f, UNIT, True, True, True, 4)['supported'])

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        saved = (copy.deepcopy(X.U), list(X.STRINGS), list(X.RELOC_ADDRS), list(X.INIT_WORDS))
        try:
            X.U[UNIT]['neighbours'] = (X.LEFT, ('_scsi_cmd_decode', 0xf00b9434))
            self.assertFalse(X.original_ok(O))
            X.U.clear(); X.U.update(copy.deepcopy(saved[0]))
            X.STRINGS[0] = (X.STRINGS[0][0], X.STRINGS[0][1][:-2] + b'X\0')
            self.assertFalse(X.original_ok(O))
            X.STRINGS[:] = saved[1]
            del X.STRINGS[30]                                               # its bytes are then uncovered non-zero
            self.assertFalse(X.original_ok(O))
            X.STRINGS[:] = saved[1]
            X.RELOC_ADDRS[:] = saved[2][:-1]
            self.assertFalse(X.original_ok(O))
            X.RELOC_ADDRS[:] = saved[2]
            X.INIT_WORDS[:] = []                                            # byte 3 (60) uncovered
            self.assertFalse(X.original_ok(O))
            X.INIT_WORDS[:] = [(0, bytes.fromhex('0000003d'))]
            self.assertFalse(X.original_ok(O))
        finally:
            X.U.clear(); X.U.update(saved[0]); X.STRINGS[:] = saved[1]; X.RELOC_ADDRS[:] = saved[2]; X.INIT_WORDS[:] = saved[3]
        self.assertTrue(X.original_ok(O))

    def test_base(self):
        self.assertEqual(X.base_sha(), X.BASE_SHA)
        self.assertEqual(len(X.base_check()), 912)


if __name__ == '__main__':
    unittest.main(verbosity=2)
