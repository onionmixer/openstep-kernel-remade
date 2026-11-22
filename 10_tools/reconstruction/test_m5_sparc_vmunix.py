#!/usr/bin/env python3
"""test_m5_sparc_vmunix.py -- plan 926: synthetic tests of m5_sparc_vmunix.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_vmunix as V
import macho_obj
from m5_sparc_vmkern import obj_symbols

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def refs():
    os.chdir(ROOT)
    return (obj_symbols(macho_obj.parse(open(V.X86_OBJ[0], 'rb').read())), obj_symbols(macho_obj.parse(open(V.M68K_OBJ[0], 'rb').read())))


def good_syms(X, M):
    undf, common = V.expected_symbols(X, M)
    return ([(n, 'SECT', '__text', True, o) for n, o in V.TEXT_PLACES] + [(n, 'UNDF', None, True, 0) for n in undf]
            + [(n, 'COMMON', None, True, v) for n, v in common.items()])


def funcs():
    out, a = [], 0
    for n, s in V.ORIG_FUNCS:
        out.append(dict(names=[n], section='__TEXT,__text', range=(a, a + s), verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0,
                        data_sections={'__DATA,__data': 'ok'}))
        a += s
    return out


PL = {'__TEXT,__text': hex(V.TEXT0), '__DATA,__data': '0xf0112000'}


def J(**kw):
    a = dict(run_ok=True, compiled=True, symbols_ok=True, kind='plain', l1=dict(verdict='OBJECT_MATCH', reasons=[]), placements=dict(PL),
             functions=funcs(), global_ok=True)
    a.update(kw)
    return V.judge(a['run_ok'], a['compiled'], a['symbols_ok'], a['kind'], a['l1'], a['placements'], a['functions'], a['global_ok'])


class T(unittest.TestCase):
    def test_commands(self):
        os.chdir(ROOT)
        C = V.commands()
        r, e = C['a00']
        self.assertEqual(len(r), 2)
        self.assertEqual(e, ['EXPECT P926a00__L2_160__vm_unix.o'])
        self.assertTrue(r[1].endswith(' -c src/src/vm/vm_unix.c -o stage/P926a00__L2_160__vm_unix.o'))
        self.assertEqual(r[0], r[1][:r[1].index(' -c ')] + ' -M src/src/vm/vm_unix.c')
        d, de = C['dm']
        self.assertEqual(d, [r[1][:r[1].index(' -c ')] + ' -E -dM src/src/vm/vm_unix.c -o stage/P926dm__vm_unix.dm'])
        self.assertEqual(de, ['EXPECT P926dm__vm_unix.dm'])
        self.assertIn(' -g -O2 -fno-omit-frame-pointer ', r[1])
        with self.assertRaises(AssertionError):
            V.dm_line('RUN /bin/cc -c a.c')

    def test_expected_symbols(self):
        X, M = refs()
        undf, common = V.expected_symbols(X, M)
        self.assertEqual(len(undf), 44)
        self.assertTrue(all(n in undf for n in ('_copyin', '_copyout', '_splsched', '_splx')))
        self.assertEqual(len(common), 14)
        self.assertEqual(common['_gc_lock'], 8)
        self.assertEqual(common['_bfreelist'], 272)
        self.assertEqual(common['_buf'], 8)
        self.assertNotIn('_pv_head_table', common)
        with self.assertRaises(AssertionError):
            V.expected_symbols(X[:-1], M)                          # a reference changed

    def test_symbol_gate(self):
        X, M = refs()
        G = good_syms(X, M)
        self.assertTrue(V.symbol_gate(X, M, G)['ok'])
        self.assertTrue(V.symbol_gate(X, M, G + [('.umul', 'UNDF', None, True, 0)])['ok'])
        undf, common = V.expected_symbols(X, M)
        for bad in ([s for s in G if s[0] != '_copyin'],                                    # a required undefined name missing
                    [s for s in G if s[0] != '_gc_lock'],                                   # a required COMMON missing
                    G + [('_pv_head_table', 'COMMON', None, True, 8)],                      # the m68k-only names
                    G + [('_x', 'UNDF', None, True, 0)],                                    # an undefined name outside the helpers
                    [s if s[0] != '_buf' else ('_buf', 'COMMON', None, True, 4) for s in G],   # COMMON size not rounded up
                    [s if s[0] != '_splx' else ('_splx', 'COMMON', None, True, 4) for s in G],  # wrong kind
                    [s if s[0] != '_bzero' else ('_bzero', 'UNDF', None, False, 0) for s in G],  # local undefined
                    G + [('_l', 'SECT', '__text', False, 8)],                               # local text
                    G + [('_d', 'SECT', '__data', True, 0)],                                # data symbol
                    G + [G[0]],                                                             # duplicate
                    [s if s[0] != '_fake_u' else ('_fake_u', 'SECT', '__text', True, s[4] + 4) for s in G]):   # wrong offset
            self.assertFalse(V.symbol_gate(X, M, bad)['ok'])

    def test_sections(self):
        self.assertEqual(V.section_kind([['__TEXT', '__text', 2368], ['__DATA', '__data', 137]]), 'plain')
        self.assertEqual(V.section_kind([['__TEXT', '__text', 2368], ['__DATA', '__bss', 8], ['__DATA', '__data', 137]]), 'bss')
        self.assertEqual(V.section_kind([['__TEXT', '__text', 2368], ['__DATA', '__data', 137], ['__DATA', '__const', 0]]), 'other')
        self.assertEqual(V.section_kind([['__TEXT', '__text', 2364], ['__DATA', '__data', 137]]), 'other')
        self.assertEqual(V.section_kind([['__TEXT', '__text', 2368]]), 'other')
        self.assertEqual(V.section_kind([['__TEXT', '__text', 2368], ['__TEXT', '__cstring', 137]]), 'other')

    def test_judge(self):
        self.assertEqual(J()['status'], 'supported')
        self.assertEqual(J(kind='other')['status'], 'invalid')
        self.assertEqual(J(symbols_ok=False)['status'], 'invalid')
        self.assertEqual(J(compiled=False)['status'], 'compile failed')
        self.assertEqual(J(run_ok=False)['status'], 'invalid')
        self.assertEqual(J(global_ok=False)['status'], 'invalid')
        self.assertEqual(J(placements=dict(PL, **{'__TEXT,__text': '0xf0089dcc'}))['status'], 'not supported')
        self.assertEqual(J(placements={'__TEXT,__text': hex(V.TEXT0), '__DATA,__data': None})['status'], 'not supported')
        f = funcs()
        self.assertEqual(J(functions=f[:-1])['status'], 'not supported')
        self.assertEqual(J(functions=[f[1], f[0]] + f[2:])['status'], 'not supported')
        g = funcs(); g[5]['refs_unverified'] = 1
        self.assertEqual(J(functions=g)['status'], 'not supported')
        g = funcs(); g[5]['range'] = (g[5]['range'][0], g[5]['range'][1] + 4)
        self.assertEqual(J(functions=g)['status'], 'not supported')
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=['__DATA,__data: fail']))['status'], 'not supported')
        # the __bss branch is reachable, and its other checks still bite
        b = funcs(); b[21]['verdict'] = 'MATCH_UNVERIFIED'; b[21]['data_sections'] = {'__DATA,__bss': 'unverified', '__DATA,__data': 'ok'}
        bl = dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified'])
        self.assertEqual(J(kind='bss', l1=bl, functions=b)['status'], 'text and data supported, bss unverified')
        self.assertEqual(J(kind='plain', l1=bl, functions=b)['status'], 'not supported')
        b2 = copy.deepcopy(b); b2[3]['bytes'] = 1
        self.assertEqual(J(kind='bss', l1=bl, functions=b2)['status'], 'not supported')
        b3 = copy.deepcopy(b); b3[21]['data_sections'] = {'__DATA,__bss': 'unverified', '__DATA,__data': 'fail'}
        self.assertEqual(J(kind='bss', l1=bl, functions=b3)['status'], 'not supported')
        self.assertEqual(J(kind='bss', l1=dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified', '__DATA,__data: fail']), functions=b)['status'], 'not supported')

    def test_collect_and_dm(self):
        ok = 'COLLECT FAILED\n   command 01 exit 1\n   EXPECT P926a00__L2_160__vm_unix.o missing, empty or not Mach-O\n'   # kr_run.py:345 form (plan 926.7)
        self.assertTrue(V.collect_fail_ok(ok, 1, V.OUT))
        self.assertFalse(V.collect_fail_ok(ok, 0, V.OUT))
        self.assertFalse(V.collect_fail_ok(ok + '   tool hashes differ\n', 1, V.OUT))
        self.assertFalse(V.collect_fail_ok('COLLECT FAILED\n   tool hashes differ\n', 1, V.OUT))
        self.assertFalse(V.collect_fail_ok('COLLECT FAILED\n   command 01 exit 1\n', 1, V.OUT))
        okd = 'COLLECT FAILED\n   command 00 exit 1\n   EXPECT P926dm__vm_unix.dm missing, empty or not Mach-O\n'
        self.assertTrue(V.collect_fail_ok(okd, 0, V.DM_OUT))
        self.assertFalse(V.collect_fail_ok(okd, 0, V.OUT))
        # plan 926.7: the dm failure shape and the unpublished-run manifest check
        real = 'COLLECT FAILED\n   EXPECT P926dm__vm_unix.dm missing, empty or not Mach-O\n'
        self.assertTrue(V.dm_failure_ok(real, [['00', '0']]))
        self.assertFalse(V.dm_failure_ok(real, [['00', '1']]))
        self.assertFalse(V.dm_failure_ok(real + '   tool hashes differ\n', [['00', '0']]))
        self.assertFalse(V.dm_failure_ok('COLLECT FAILED\n   EXPECT P926a00__L2_160__vm_unix.o missing, empty or not Mach-O\n', [['00', '0']]))
        files = {'stage/_log/00.out': ('a' * 64, 10), 'stage/_log/00.err': ('e' * 64, 0)}
        lines = ['a' * 64 + ' 10 stage/_log/00.out', 'e' * 64 + ' 0 stage/_log/00.err', '']
        self.assertTrue(V.manifest_ok(lines, files))
        self.assertFalse(V.manifest_ok(lines + [lines[0]], files))                          # duplicate entry
        self.assertFalse(V.manifest_ok(lines[:1], files))                                    # a file not in the manifest
        self.assertFalse(V.manifest_ok(['b' * 64 + ' 10 stage/_log/00.out', lines[1]], files))  # hash differs
        self.assertFalse(V.manifest_ok([lines[0].replace(' 10 ', ' 11 '), lines[1]], files))   # size differs
        d = V.dm_extract('#define sparc 1\n#define __sparc__ 1\n#define NeXT 1\n#define NCPUS 1\n#define NCPUS 2\n#define DRIVERKIT 1\n')
        self.assertEqual(d['sparc'], '#define sparc 1')
        self.assertEqual(d['NCPUS'], '#define NCPUS 2')
        self.assertIsNone(d['sun'])
        self.assertIsNone(d['i386'])
        self.assertEqual(set(d), set(V.DM_NAMES))


if __name__ == '__main__':
    unittest.main(verbosity=2)
