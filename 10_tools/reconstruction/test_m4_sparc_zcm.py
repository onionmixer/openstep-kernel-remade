#!/usr/bin/env python3
"""test_m4_sparc_zcm.py -- plan 969: tests of m4_sparc_zcm.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_zcm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DD = [('_debug_flag', 'SECT', '__data', True, 60), ('_zs_ops', 'SECT', '__data', True, 4), ('_zs_proto', 'SECT', '__data', True, 292),
      ('_zsops_null', 'SECT', '__data', True, 188)]
LOC = ('_zsunit', 'SECT', '__data', False, 0)
NAMES = {'_zscom', '_printf'}


def fake_ob(text=None, data=None, bss=False, syms=None, relocs=(), dalign=3):
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else 2172, flags=0, align=2, relocs=list(relocs)),
            dict(index=2, segname='__DATA', sectname='__data', size=data if data is not None else 304, flags=0, align=dalign, relocs=[])]
    if bss:
        secs.append(dict(index=3, segname='__DATA', sectname='__bss', size=4, flags=1, align=2, relocs=[]))
    sy = [dict(name=n, stab=False, kind=k, ext=e) for n, k, ss, e, v in (syms if syms is not None else fake_syms())]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=sy)


def fake_syms():
    a0 = X.FUNCS[0][1]
    s = [(n, 'SECT', '__text', True, a - a0) for n, a, sz in X.FUNCS]
    return s + list(DD) + [LOC, ('_printf', 'UNDF', None, True, 0), ('_zsops_async', 'UNDF', None, True, 0), ('_zscom', 'COMMON', None, True, 4)]


def rel(a, t=0, length=2, pcrel=False):
    return dict(scattered=False, address=a, symbolnum=1, pcrel=pcrel, length=length, extern=False, type=t)


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_unit(self):
        self.assertEqual(sum(s for n, a, s in X.FUNCS), 0xf00bb4d0 - 0xf00bac54)
        self.assertEqual(sum(s for n, a, s in X.FUNCS), 2172)
        self.assertTrue(all(X.FUNCS[k][1] + X.FUNCS[k][2] == X.FUNCS[k + 1][1] for k in range(len(X.FUNCS) - 1)))
        self.assertEqual((X.FUNCS[0][1], X.FUNCS[-1][1] + X.FUNCS[-1][2]), (0xf00bac54, 0xf00bb4d0))
        self.assertEqual(len(X.FUNCS), 9)
        self.assertEqual(X.DATA, 0xf011f9c8 + 328)
        self.assertEqual(X.DATA + X.DATA_LEN[1], 0xf011f9c8 + 632)
        self.assertEqual(X.NEIGHBOURS[0][1] + X.NEIGHBOURS[0][2], X.FUNCS[0][1])
        self.assertEqual(X.DATA - len(X.BEFORE), 0xf011f9c8 + 320)
        self.assertEqual([a + 328 for a in X.RELOC_ADDRS], [336, 340, 516, 520, 524, 528, 532, 536, 620, 624])
        self.assertEqual([k + 328 for k in X.STRING_OFFSETS] + [X.ZS_STRING[0] + 328], [392, 424, 472, 496, 544, 568, 592, 384])
        self.assertEqual(len(X.RELOC_TARGETS), len(X.RELOC_ADDRS))
        self.assertEqual((X.LOCAL_TEXT, X.LOCAL_DATA, X.LOCAL_SIZE, X.MAX_ITER, X.DATA_LEN), ([], 0, 4, 8, (304, 304)))

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual(len(runs), 2)
        c = runs[1].split()
        self.assertEqual(len(c), len(x))
        self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
        self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                         ('sparc', '-O2', 'src/src/bsd/dev/sparc/zs_common.c', 'stage/P969p01__Z1__zs_common.o'))
        self.assertEqual(runs[0], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/bsd/dev/sparc/zs_common.c']))
        self.assertEqual(exps, ['EXPECT P969p01__Z1__zs_common.o'])
        for bad in ('00', '09'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_paths(self):
        self.assertEqual((X.stage('01'), X.rid('01'), X.cand('01'), X.out('01')),
                         ('08_build/runs/tools/m4p969-p01-stage', 'm4p969-sparc-p01', 'scratch/p969/iter/p01/zs_common.c', 'P969p01__Z1__zs_common.o'))
        self.assertEqual(X.fp('08'), ('08_build/artifacts/m4p969/p08-tools-pre.txt', '08_build/artifacts/m4p969/p08-tools-post.txt'))
        self.assertEqual(X.collect_path('02'), 'scratch/p969/collect-p02.out')

    def test_gates(self):
        self.assertTrue(X.gate_ok(X.gates(fake_ob(), fake_syms(), NAMES, DD)))
        for bad in (dict(text=2168), dict(data=300), dict(data=308), dict(bss=True)):
            self.assertFalse(X.gate_ok(X.gates(fake_ob(**bad), fake_syms(), NAMES, DD)), bad)
        s = fake_syms(); s[2] = (s[2][0], 'SECT', '__text', False, s[2][4])                    # zslevel6intr made static
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), s, NAMES, DD)))
        s = fake_syms(); s[9] = ('_debug_flag', 'SECT', '__data', True, 56)                     # data symbol moved
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), s, NAMES, DD)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob(), fake_syms() + [('_q', 'COMMON', None, True, 4)], NAMES, DD)))
        g = X.gates(fake_ob(), fake_syms(), NAMES, DD)
        self.assertEqual((g['commons'], g['undefined']), (['_zscom'], ['_printf', '_zsops_async']))

    def test_local_data(self):
        def ok(sy, **kw):
            img = kw.pop('image', NAMES)
            return X.gate_ok(X.gates(fake_ob(syms=sy, **kw), sy, NAMES, DD, img))
        base = fake_syms()
        self.assertTrue(ok(base))
        self.assertFalse(ok([x for x in base if x != LOC]))                                     # none
        self.assertFalse(ok(base + [('_two', 'SECT', '__data', False, 0)]))                     # two
        self.assertFalse(ok([x for x in base if x != LOC] + [('_zsunit', 'SECT', '__data', False, 324)]))    # elsewhere
        self.assertFalse(ok([x for x in base if x != LOC] + [('_zsunit', 'SECT', '__data', True, 0)]))       # external
        self.assertFalse(ok(base, image={'_zsunit'} | NAMES))                                   # an image name on a local definition
        self.assertTrue(ok(base, dalign=4))                                                     # 0xf011fb10 is a multiple of 16
        self.assertFalse(ok(base, dalign=5))                                                    # but not of 32

    def _data(self):
        orig = bytearray(304)
        for a in X.RELOC_ADDRS:
            orig[a:a + 4] = b'\xf0\x0b\xb2\x4c'
        orig[56:59] = b'zs\0'; orig[64:69] = b'abcd\0'
        orig = bytes(orig)
        obj = bytearray(orig)
        for a in X.RELOC_ADDRS:
            obj[a:a + 4] = bytes(4)
        st = sorted([(64, b'abcd\0'), X.ZS_STRING])
        l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=10)
        return orig, bytes(obj), st, l1

    def test_data_check_z(self):
        orig, obj, st, l1 = self._data()
        rl = [rel(a) for a in X.RELOC_ADDRS]
        r = X.data_check_z(obj, rl, orig, st, l1)
        self.assertTrue(r['ok'] and r['exact_size_ok'] and r['terminator_ok'] and r['zs_string_ok'] and r['reloc_addrs_ok'], r)
        r = X.data_check_z(obj[:300], rl, orig, st, l1)                                        # short (the tail would be zero)
        self.assertTrue(r['uncovered_zero'] and not r['exact_size_ok'] and not r['ok'])
        bad = bytearray(obj); bad[300:304] = b'\0\0\0\1'
        self.assertFalse(X.data_check_z(bytes(bad), rl, orig, st, l1)['ok'])                    # no terminator
        bad = bytearray(obj); bad[56:59] = b'zt\0'
        self.assertFalse(X.data_check_z(bytes(bad), rl, orig, st, l1)['ok'])                    # "zs" broken
        self.assertFalse(X.data_check_z(obj, rl, orig, [(64, b'abcd\0')], l1)['ok'])            # "zs" missing from the list
        self.assertFalse(X.data_check_z(obj, rl[:-1], orig, st, dict(l1, references=9))['ok'])  # one relocation less
        self.assertFalse(X.data_check_z(obj, rl, orig, st, dict(l1, refs_differ=1))['ok'])
        self.assertFalse(X.data_check_z(None, [], orig, st, l1)['ok'])

    def _functions(self):
        a0 = X.FUNCS[0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s], verdict='MATCH', bytes=0,
                     refs_differ=0, refs_unverified=0) for n, a, s in X.FUNCS]

    def test_judge(self):
        g = X.gates(fake_ob(), fake_syms(), NAMES, DD)
        f = self._functions()
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = X.want_places()
        self.assertTrue(X.judge(True, True, True, g, ok, pl, f, True, True, True)['supported'])
        for se in (False, None, 1):
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f, True, True, se)['supported'], se)
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f, True, False, True)['supported'])
        self.assertEqual(X.judge(False, True, True, g, ok, pl, f, True, True, True)['status'], 'invalid')
        for k, v in (('bytes', 4), ('refs_differ', 1), ('refs_unverified', 1), ('verdict', 'MATCH_UNVERIFIED'), ('range', [0, 64])):
            f2 = copy.deepcopy(f); f2[4][k] = v
            self.assertFalse(X.judge(True, True, True, g, ok, pl, f2, True, True, True)['supported'], k)
        self.assertFalse(X.judge(True, True, True, g, ok, dict(pl, **{'__DATA,__data': hex(0xf011faf0)}), f, True, True, True)['supported'])

    def test_original(self):
        import m5_sparc_probe as P
        ok, dd, st, orig = X.original_facts(P.OrigImg('sparc'))
        self.assertTrue(ok)
        self.assertEqual((dd, len(st), len(orig)), (DD, 8, 304))
        self.assertEqual([k for k, s in st], [56, 64, 96, 144, 168, 216, 240, 264])
        self.assertEqual(st[0], (56, b'zs\0'))
        self.assertEqual((orig[0:4], orig[300:304]), (bytes(4), bytes(4)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
