#!/usr/bin/env python3
"""test_m4_sparc_zam.py -- plan 973: tests of m4_sparc_zam.py (pure parts; expectations rebuilt here, negative cases; plan 973.4 row 9)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_zam as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DD = [('_zs_speeds', 'SECT', '__data', True, 0), ('_zsops_async', 'SECT', '__data', True, 36), ('_zsticks', 'SECT', '__data', True, 32)]
LOC = ('_first', 'SECT', '__data', False, 60)
TAIL = ('_spare', 'SECT', '__data', False, 64)
NAMES = {'_zs_tty', '_linesw', '_timeout'}


def fake_ob(text=None, data=None, bss=False, relocs=(), dalign=2):
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else 5632, flags=0, align=2, relocs=list(relocs)),
            dict(index=2, segname='__DATA', sectname='__data', size=data if data is not None else 64, flags=0, align=dalign, relocs=[])]
    if bss:
        secs.append(dict(index=3, segname='__DATA', sectname='__bss', size=4, flags=1, align=2, relocs=[]))
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=[])


def fake_syms(tail=False):
    a0 = X.FUNCS[0][1]
    s = [(n, 'SECT', '__text', True, a - a0) for n, a, sz in X.FUNCS]
    return s + list(DD) + [LOC] + ([TAIL] if tail else []) + [('_timeout', 'UNDF', None, True, 0), ('_zs_tty', 'COMMON', None, True, 544)]


def with_syms(ob, sy):
    ob = dict(ob)
    ob['symbols'] = [dict(name=n, stab=False, kind=k, ext=e) for n, k, ss, e, v in sy]
    return ob


def rel(a, t=0, length=2, pcrel=False):
    return dict(scattered=False, address=a, symbolnum=1, pcrel=pcrel, length=length, extern=False, type=t)


def g(sy=None, image=None, **kw):
    sy = fake_syms() if sy is None else sy
    return X.gates(with_syms(fake_ob(**kw), sy), sy, NAMES, DD, image)


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_unit(self):
        self.assertEqual(sum(s for n, a, s in X.FUNCS), 0xf00bac54 - 0xf00b9654)
        self.assertEqual((sum(s for n, a, s in X.FUNCS), len(X.FUNCS)), (5632, 21))
        self.assertTrue(all(X.FUNCS[k][1] + X.FUNCS[k][2] == X.FUNCS[k + 1][1] for k in range(len(X.FUNCS) - 1)))
        self.assertEqual((X.FUNCS[0][1], X.FUNCS[-1][1] + X.FUNCS[-1][2]), (0xf00b9654, 0xf00bac54))
        self.assertEqual(X.NEIGHBOURS[0][1] + X.NEIGHBOURS[0][2], X.FUNCS[0][1])
        self.assertEqual(X.NEIGHBOURS[1][1], X.FUNCS[-1][1] + X.FUNCS[-1][2])
        self.assertEqual((X.DATA, X.DATA + X.DATA_LEN[1]), (0xf011f9c8 + 260, 0xf011f9c8 + 328))
        self.assertEqual([a + 260 for a in X.RELOC_ADDRS], [296, 300, 304, 308, 312, 316])
        self.assertEqual(len(X.RELOC_TARGETS), len(X.RELOC_ADDRS))
        self.assertEqual((X.LOCAL_TEXT, X.LOCAL_DATA, X.LOCAL_TAIL, X.LOCAL_SIZE, X.MAX_ITER, X.DATA_SIZES, X.N_STRINGS),
                         ([], 60, 64, 4, 8, (64, 68), 0))
        self.assertEqual((X.local_offsets(64), X.local_offsets(68), X.local_offsets(66)), ([60], [60, 64], [None]))

    def test_lines(self):
        gx = open(W.G1X_CMD).read()
        x = [l for l in gx.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(gx, '01')
        c = runs[1].split()
        self.assertEqual((len(runs), len(c)), (2, len(x)))
        self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
        self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                         ('sparc', '-O2', 'src/src/bsd/dev/sparc/zs_async.c', 'stage/P973p01__A1__zs_async.o'))
        self.assertEqual(runs[0], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/bsd/dev/sparc/zs_async.c']))
        self.assertEqual(exps, ['EXPECT P973p01__A1__zs_async.o'])
        for bad in ('00', '09'):
            with self.assertRaises(AssertionError):
                X.commands_from(gx, bad)

    def test_paths(self):
        self.assertEqual((X.stage('01'), X.rid('01'), X.cand('01'), X.out('01')),
                         ('08_build/runs/tools/m4p973-p01-stage', 'm4p973-sparc-p01', 'scratch/p973/iter/p01/zs_async.c', 'P973p01__A1__zs_async.o'))
        self.assertEqual(X.fp('08'), ('08_build/artifacts/m4p973/p08-tools-pre.txt', '08_build/artifacts/m4p973/p08-tools-post.txt'))
        self.assertEqual(X.collect_path('02'), 'scratch/p973/collect-p02.out')

    def test_gates(self):
        self.assertTrue(X.gate_ok(g()))
        self.assertTrue(X.gate_ok(g(fake_syms(tail=True), data=68)))                          # the 68-byte form with the tail local
        for n in (60, 65, 66, 67, 72):
            self.assertFalse(X.gate_ok(g(data=n)), n)
            self.assertFalse(X.gate_ok(g(fake_syms(tail=True), data=n)), n)
        self.assertFalse(X.gate_ok(g(data=68)))                                               # 68 without the tail local
        self.assertFalse(X.gate_ok(g(fake_syms(tail=True))))                                  # 64 with a tail local
        for bad in (dict(text=5628), dict(bss=True)):
            self.assertFalse(X.gate_ok(g(**bad)), bad)
        s = fake_syms(); k = [i for i, x in enumerate(s) if x[0] == '_zsopen'][0]
        s[k] = ('_zsopen', 'SECT', '__text', False, s[k][4])                                 # made static
        self.assertFalse(X.gate_ok(g(s)))
        s = fake_syms(); k = [i for i, x in enumerate(s) if x[0] == '_zsticks'][0]
        s[k] = ('_zsticks', 'SECT', '__data', True, 28)                                      # data symbol moved
        self.assertFalse(X.gate_ok(g(s)))
        self.assertFalse(X.gate_ok(g(fake_syms() + [('_q', 'COMMON', None, True, 4)])))
        r = g()
        self.assertEqual((r['commons'], r['undefined']), (['_zs_tty'], ['_timeout']))

    def test_local_data(self):
        base = fake_syms()
        self.assertFalse(X.gate_ok(g([x for x in base if x != LOC])))                          # none
        self.assertFalse(X.gate_ok(g(base + [('_two', 'SECT', '__data', False, 0)])))           # two
        self.assertFalse(X.gate_ok(g([x for x in base if x != LOC] + [('_first', 'SECT', '__data', False, 56)])))   # elsewhere
        self.assertFalse(X.gate_ok(g([x for x in base if x != LOC] + [('_first', 'SECT', '__data', True, 60)])))    # external
        self.assertFalse(X.gate_ok(g(base, image={'_first'} | NAMES)))                          # an image name on a local definition
        self.assertFalse(X.gate_ok(g(base, dalign=3)))                                          # 0xf011facc is not a multiple of 8

    def _data(self, n=64):
        orig = bytearray(68)
        for a in X.RELOC_ADDRS:
            orig[a:a + 4] = b'\xf0\x0b\x96\x54'
        orig[0:4] = b'\x00\x00\x0b\xfe'; orig[32:36] = b'\0\0\0\3'; orig[60:64] = X.LOCAL_VALUE
        orig = bytes(orig)
        obj = bytearray(orig[:n])
        for a in X.RELOC_ADDRS:
            obj[a:a + 4] = bytes(4)
        l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=6)
        return orig, bytes(obj), [], l1

    def test_data_check_a(self):
        rl = [rel(a) for a in X.RELOC_ADDRS]
        for n in (64, 68):
            orig, obj, st, l1 = self._data(n)
            r = X.data_check_a(obj, rl, orig, st, l1)
            self.assertTrue(r['ok'] and r['size_ok'] and r['reloc_addrs_ok'], (n, r))
        orig, obj, st, l1 = self._data(64)
        self.assertFalse(X.data_check_a(obj[:60], rl, orig, st, l1)['ok'])                      # 60 B: size, and the flag word uncovered
        bad = bytearray(obj); bad[60:64] = bytes(4)
        self.assertFalse(X.data_check_a(bytes(bad), rl, orig, st, l1)['ok'])                    # flag 0
        o2 = bytearray(orig); o2[64:68] = b'\0\0\0\1'
        self.assertFalse(X.data_check_a(obj, rl, bytes(o2), st, l1)['ok'])                      # uncovered tail not zero
        self.assertFalse(X.data_check_a(obj, rl[:-1], orig, st, dict(l1, references=5))['ok'])  # one relocation less
        self.assertFalse(X.data_check_a(obj, rl[:-1] + [rel(60)], orig, st, l1)['ok'])          # a relocation elsewhere
        self.assertFalse(X.data_check_a(obj, rl, orig, st, dict(l1, refs_differ=1))['ok'])
        self.assertFalse(X.data_check_a(None, [], orig, st, l1)['ok'])

    def _functions(self):
        a0 = X.FUNCS[0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s], verdict='MATCH', bytes=0,
                     refs_differ=0, refs_unverified=0) for n, a, s in X.FUNCS]

    def test_judge(self):
        gg = g()
        f = self._functions()
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = X.want_places()
        self.assertTrue(X.judge(True, True, True, gg, ok, pl, f, True, True, True)['supported'])
        for se in (False, None, 1):
            self.assertFalse(X.judge(True, True, True, gg, ok, pl, f, True, True, se)['supported'], se)
        self.assertFalse(X.judge(True, True, True, gg, ok, pl, f, True, False, True)['supported'])
        self.assertEqual(X.judge(False, True, True, gg, ok, pl, f, True, True, True)['status'], 'invalid')
        for k, v in (('bytes', 4), ('refs_differ', 1), ('refs_unverified', 1), ('verdict', 'MATCH_UNVERIFIED'), ('range', [0, 64])):
            f2 = copy.deepcopy(f); f2[10][k] = v
            self.assertFalse(X.judge(True, True, True, gg, ok, pl, f2, True, True, True)['supported'], k)
        self.assertFalse(X.judge(True, True, True, gg, ok, dict(pl, **{'__DATA,__data': hex(0xf011fb10)}), f, True, True, True)['supported'])

    def test_original(self):
        import m5_sparc_probe as P
        ok, dd, st, orig = X.original_facts(P.OrigImg('sparc'))
        self.assertTrue(ok)
        self.assertEqual((dd, st, len(orig)), (DD, [], 68))
        self.assertEqual((orig[0:4], orig[32:36], orig[60:64], orig[64:68]), (bytes.fromhex('00000bfe'), b'\0\0\0\3', b'\0\0\0\1', bytes(4)))

    def test_pins(self):
        self.assertEqual(X.base_sha(), X.BASE_SHA)
        self.assertEqual(len(X.base_check()), 907)


if __name__ == '__main__':
    unittest.main(verbosity=2)
