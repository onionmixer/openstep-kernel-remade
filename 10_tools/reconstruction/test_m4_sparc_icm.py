#!/usr/bin/env python3
"""test_m4_sparc_icm.py -- plan 965: tests of m4_sparc_icm.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_icm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DD = [('_a', 'SECT', '__data', True, 40), ('_b', 'SECT', '__data', True, 56)]


def fake_ob(text=None, data=None, bss=False, syms=None, relocs=(), dalign=3):
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else 2564, flags=0, align=2, relocs=list(relocs)),
            dict(index=2, segname='__DATA', sectname='__data', size=data if data is not None else 15122, flags=0, align=dalign, relocs=[])]
    if bss:
        secs.append(dict(index=3, segname='__DATA', sectname='__bss', size=4, flags=1, align=2, relocs=[]))
    sy = [dict(name=n, stab=False, kind=k, ext=e) for n, k, ss, e, v in (syms if syms is not None else fake_syms())]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=sy)


LOC = ('_iom_unused', 'SECT', '__data', False, X.LOCAL_DATA)


def fake_syms():
    a0 = X.FUNCS[0][1]
    s = [(n, 'SECT', '__text', n not in X.LOCAL_TEXT, a - a0) for n, a, sz in X.FUNCS]
    return s + list(DD) + [LOC, ('_panic', 'UNDF', None, True, 0), ('_DVMA', 'UNDF', None, True, 0), ('_ioptes', 'COMMON', None, True, 4)]


def rel(a, t=0, length=2, pcrel=False):
    return dict(scattered=False, address=a, symbolnum=2, pcrel=pcrel, length=length, extern=False, type=t)


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_unit(self):
        self.assertEqual(sum(s for n, a, s in X.FUNCS), 0xf0099a24 - 0xf0099020)
        self.assertTrue(all(X.FUNCS[k][1] + X.FUNCS[k][2] == X.FUNCS[k + 1][1] for k in range(len(X.FUNCS) - 1)))
        self.assertEqual((X.FUNCS[0][1], X.FUNCS[-1][1] + X.FUNCS[-1][2]), (0xf0099020, 0xf0099a24))
        self.assertEqual(len(X.FUNCS), 15)
        self.assertEqual(X.DATA + X.DATA_LEN[1], 0xf0117050)
        self.assertEqual(X.NEIGHBOURS[0][1] + X.NEIGHBOURS[0][2], X.FUNCS[0][1])

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual(len(runs), 2)
        c = runs[1].split()
        self.assertEqual(len(c), len(x))
        self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
        self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]), ('sparc', '-O2', 'src/src/machdep/sparc/intr_iom.c', 'stage/P965p01__I1__intr_iom.o'))
        self.assertEqual(runs[0], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/intr_iom.c']))
        self.assertEqual(exps, ['EXPECT P965p01__I1__intr_iom.o'])
        for bad in ('00', '10'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)
        with self.assertRaises(AssertionError):
            X.commands_from(g.replace(' -c src/src/machdep/i386/machdep.c ', ' -c src/src/machdep/i386/machdepX.c '), '01')

    def test_defs_strings(self):
        sy = [dict(name='_x', stab=False, kind='SECT', value=100, ext=True), dict(name='_y', stab=False, kind='SECT', value=140, ext=False),
              dict(name='_z', stab=False, kind='SECT', value=200, ext=True), dict(name='_s', stab=True, kind='SECT', value=120, ext=False)]
        self.assertEqual(X.data_defs_from(sy, 100, 200), [('_x', 'SECT', '__data', True, 0), ('_y', 'SECT', '__data', False, 40)])
        b = b'abc\0\0\0\0\0Level %d\n\0\0\0VME \0\0\0'
        self.assertEqual(X.strings_from(b), [(b.index(b'Level'), b'Level %d\n\0'), (b.index(b'VME'), b'VME \0')])

    def test_gates(self):
        names = {'_ioptes', '_panic'}
        self.assertTrue(X.gate_ok(X.gates(fake_ob(), fake_syms(), names, DD)))
        self.assertTrue(X.gate_ok(X.gates(fake_ob(), fake_syms(), names, DD, names | {'_softint'})))
        self.assertTrue(X.gate_ok(X.gates(fake_ob(data=15128), fake_syms(), names, DD)))
        self.assertTrue(X.gate_ok(X.gates(fake_ob(data=15125), fake_syms(), names, DD)))          # inclusive range, not tuple membership
        for bad in (dict(text=2560), dict(data=15121), dict(data=15129), dict(bss=True)):
            self.assertFalse(X.gate_ok(X.gates(fake_ob(**bad), fake_syms(), names, DD)), bad)
        s = fake_syms(); s[0] = (s[0][0], 'SECT', '__text', False, 0)                          # binding flipped
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), s, names, DD)))
        s = [x for x in fake_syms() if x[0] != '_addioname'] + [('_addioname', 'SECT', '__text', True, 0xf009921c - 0xf0099020)]
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), s, names, DD)))                           # the static helper made external
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), fake_syms(), names, DD[:1])))             # a data definition missing from the list
        s = fake_syms(); s[15] = ('_a', 'SECT', '__data', True, 44)                             # data symbol moved
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), s, names, DD)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), fake_syms() + [('_q', 'COMMON', None, True, 4)], names, DD)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), fake_syms() + [('_panic', 'UNDF', None, True, 0)], names, DD)))
        g = X.gates(fake_ob(), fake_syms(), names, DD)
        self.assertEqual((g['commons'], g['undefined']), (['_ioptes'], ['_DVMA', '_panic']))

    def test_local_data(self):                                                                  # plan 965.5 / 965.6 (D281)
        names = {'_ioptes', '_panic'}
        def ok(sy, **kw):
            img = kw.pop('image', names)
            return X.gate_ok(X.gates(fake_ob(syms=sy, **kw), sy, names, DD, img))
        base = fake_syms()
        self.assertTrue(ok(base))
        self.assertTrue(ok([x for x in base if x != LOC] + [('_other_name', 'SECT', '__data', False, X.LOCAL_DATA)]))  # name not checked
        self.assertFalse(ok([x for x in base if x != LOC]))                                     # none
        self.assertFalse(ok(base + [('_two', 'SECT', '__data', False, X.LOCAL_DATA)]))          # two
        self.assertFalse(ok([x for x in base if x != LOC] + [('_iom_unused', 'SECT', '__data', False, X.LOCAL_DATA + 4)]))   # elsewhere
        self.assertFalse(ok([x for x in base if x != LOC] + [('_iom_unused', 'SECT', '__data', True, X.LOCAL_DATA)]))        # external
        self.assertFalse(ok([x for x in base if x != LOC] + [('_iom_unused', 'SECT', '__bss', False, X.LOCAL_DATA)]))        # in __bss
        self.assertFalse(ok(base, image={'_iom_unused'} | names))                               # an image name on a local definition
        self.assertFalse(ok(base, image={'_addioname'} | names))                                # also for the local text helper
        k = [x[0] for x in base].index('_iom_unused')
        r = dict(scattered=False, address=8, symbolnum=k, pcrel=False, length=2, extern=True, type=0)
        self.assertFalse(ok(base, relocs=[r]))                                                  # external relocation to the local definition
        self.assertTrue(ok(base, relocs=[dict(r, extern=False)]))                               # a section relocation is L1's business
        self.assertFalse(ok(base, dalign=4))                                                    # 0xf0113538 is not a multiple of 16

    def test_reloc_mask(self):
        m = X.reloc_mask(16, [rel(4), rel(12)])
        self.assertEqual(list(m), [0] * 4 + [1] * 4 + [0] * 4 + [1] * 4)
        for bad in ([rel(13)], [rel(4, t=2)], [rel(4, length=1)], [rel(4, pcrel=True)]):
            with self.assertRaises(AssertionError):
                X.reloc_mask(16, bad)

    def test_data_check(self):
        orig = bytearray(40)
        orig[0:6] = b'abcde\0'; orig[16:20] = b'\xf0\x11\x35\x84'
        orig = bytes(orig)
        st = [(0, b'abcde\0')]
        obj = bytearray(orig[:36]); obj[16:20] = b'\0\0\x10\x00'                                 # unrelocated pointer word
        l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=1)
        r = X.data_check(bytes(obj), [rel(16)], orig, st, l1)
        self.assertTrue(r['ok'] and r['uncovered'] == 4 and r['uncovered_zero'])
        self.assertFalse(X.data_check(bytes(obj), [], orig, st, dict(l1, references=0))['ok'])  # pointer word not masked
        self.assertFalse(X.data_check(bytes(obj), [rel(16)], orig, st, dict(l1, refs_differ=1))['ok'])
        self.assertFalse(X.data_check(bytes(obj), [rel(16)], orig, st, dict(l1, refs_unverified=1))['ok'])
        self.assertFalse(X.data_check(bytes(obj), [rel(16)], orig, st, dict(l1, references=2))['ok'])
        self.assertFalse(X.data_check(bytes(obj), [rel(16)], orig, st, None)['ok'])
        self.assertFalse(X.data_check(bytes(obj), [rel(0)], orig, st, l1)['ok'])                # relocation inside a string
        bad = bytearray(obj); bad[30] = 1
        self.assertFalse(X.data_check(bytes(bad), [rel(16)], orig, st, l1)['ok'])
        o2 = bytearray(orig); o2[38] = 1
        self.assertFalse(X.data_check(bytes(obj), [rel(16)], bytes(o2), st, l1)['ok'])         # uncovered tail not zero
        self.assertFalse(X.data_check(bytes(obj), [rel(16, t=2)], orig, st, l1)['ok'])
        self.assertFalse(X.data_check(None, [], orig, st, l1)['ok'])
        self.assertFalse(X.data_check(orig + b'\0', [], orig, st, dict(l1, references=0))['ok'])   # longer than the interval

    def _functions(self):
        a0 = X.FUNCS[0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s], verdict='MATCH', bytes=0,
                     refs_differ=0, refs_unverified=0) for n, a, s in X.FUNCS]

    def test_judge(self):
        g = X.gates(fake_ob(), fake_syms(), {'_ioptes', '_panic'}, DD)
        f = self._functions()
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = X.want_places()
        self.assertTrue(X.judge(True, True, True, g, ok, pl, f, True, True)['supported'])
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f, True, False)['supported'])       # data
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f, False, True)['supported'])       # global
        self.assertEqual(X.judge(False, True, True, g, ok, pl, f, True, True)['status'], 'invalid')
        self.assertEqual(X.judge(True, False, False, None, None, None, None, True, False)['status'], 'preprocess failed')
        self.assertEqual(X.judge(True, True, False, None, None, None, None, True, False)['status'], 'compile failed')
        self.assertFalse(X.judge(True, True, True, g, dict(verdict='NOT_MATCH', reasons=['x']), pl, f, True, True)['supported'])
        self.assertFalse(X.judge(True, True, True, g, dict(verdict='OBJECT_MATCH', reasons=['x']), pl, f, True, True)['supported'])
        for k, v in (('bytes', 4), ('refs_differ', 1), ('refs_unverified', 1), ('verdict', 'MATCH_UNVERIFIED'), ('range', [0, 64])):
            f2 = copy.deepcopy(f); f2[3][k] = v
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f2, True, True)['supported'], k)
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f[:-1], True, True)['supported'])
        self.assertFalse(X.judge(True, True, True, g, ok, dict(pl, **{'__DATA,__data': hex(0xf0113534)}), f, True, True)['supported'])
        g2 = X.gates(fake_ob(bss=True), fake_syms(), {'_ioptes', '_panic'}, DD)
        self.assertEqual(X.judge(True, True, True, g2, ok, pl, f, True, True)['status'], 'gate')

    def test_original(self):
        import m5_sparc_probe as P
        ok, dd, st, orig = X.original_facts(P.OrigImg('sparc'))
        self.assertTrue(ok)
        self.assertEqual((len(dd), len(st), len(orig)), (65, 21, 15128))
        self.assertEqual(sorted(x[4] for x in dd)[0], 40)
        self.assertEqual(st[0], (0, b'Level %d %sinterrupt not serviced\n\0'))
        self.assertEqual(sum(1 for k, s in st if k in (40, 56, 64)), 3)                       # the three busname strings
        self.assertEqual(orig[X.LOCAL_DATA:X.LOCAL_DATA + 4], bytes(4))
        self.assertEqual([v for n, k, s, e, v in dd if n == '_dvma_incoherent'], [X.LOCAL_DATA + 4])


if __name__ == '__main__':
    unittest.main(verbosity=2)
