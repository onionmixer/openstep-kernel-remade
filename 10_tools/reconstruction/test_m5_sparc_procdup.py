#!/usr/bin/env python3
"""test_m5_sparc_procdup.py -- plan 927: synthetic tests of m5_sparc_procdup.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_procdup as Q
import m5_sparc_vmunix as V
import macho_obj
from m5_sparc_vmkern import obj_symbols

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def main_text():
    os.chdir(ROOT)
    return open(V.MAIN, encoding='latin1').read()


def refs():
    os.chdir(ROOT)
    return (obj_symbols(macho_obj.parse(open(V.X86_OBJ[0], 'rb').read())), obj_symbols(macho_obj.parse(open(V.M68K_OBJ[0], 'rb').read())))


def good_syms(X, M):
    undf, common = Q.expected_symbols(X, M)
    return ([(n, 'SECT', '__text', True, o) for n, o in V.TEXT_PLACES] + [(n, 'UNDF', None, True, 0) for n in undf]
            + [(n, 'COMMON', None, True, v) for n, v in common.items()])


class T(unittest.TestCase):
    def test_edit(self):
        m = main_text()
        t = Q.edit_p01(m)
        L = t.split('\n')
        self.assertEqual(L[318:321], Q.ARM)                        # after line 318
        self.assertEqual(L[317], Q.ANCHORS[318])
        self.assertEqual(L[321], '')
        self.assertEqual(t.count('\n'), 727)
        self.assertEqual(t.replace('\n'.join(Q.ARM) + '\n', '', 1), m)
        with self.assertRaises(AssertionError):
            Q.edit_p01(m.replace('inherit = TRUE', 'inherit = 1'))       # anchor changed (also the pinned SHA)
        with self.assertRaises(AssertionError):
            Q.edit_p01(t)                                                 # already edited

    def test_stderr(self):
        m = main_text()
        lm = Q.line_map(Q.edit_p01(m))
        self.assertEqual(lm[627], 630)
        self.assertEqual(lm[318], 318)
        self.assertEqual(lm[319], 322)
        x = open(V.X86_ERR[0], 'rb').read()
        e = Q.expected_stderr(x, lm)
        self.assertEqual(e, x.replace(b'vm_unix.c:627:', b'vm_unix.c:630:'))
        self.assertNotEqual(e, x)
        with self.assertRaises(AssertionError):
            Q.expected_stderr(x + b'src/src/vm/vm_unix.c:12: warning: x\n', lm)

    def test_commands(self):
        os.chdir(ROOT)
        r, e = Q.commands()
        r6, e6 = V.commands()['a00']
        self.assertEqual(e, ['EXPECT P927p01__L2_160__vm_unix.o'])
        self.assertEqual(r[0], r6[0])
        self.assertEqual(r[1], r6[1].replace('P926a00__', 'P927p01__'))
        self.assertTrue(r[1].endswith(' -c src/src/vm/vm_unix.c -o stage/P927p01__L2_160__vm_unix.o'))

    def test_symbols(self):
        X, M = refs()
        undf, common = Q.expected_symbols(X, M)
        self.assertEqual(len(undf), 47)
        self.assertTrue(all(n in undf for n in ('_memcpy', '_simple_lock_try', '_flush_user_windows_to_stack', '_copyin', '_splx')))
        self.assertEqual(len(common), 14)
        G = good_syms(X, M)
        self.assertTrue(Q.symbol_gate(X, M, G)['ok'])
        self.assertTrue(Q.symbol_gate(X, M, G + [('.urem', 'UNDF', None, True, 0)])['ok'])
        for bad in ([s for s in G if s[0] != '_flush_user_windows_to_stack'],
                    [s for s in G if s[0] != '_memcpy'],
                    [s for s in G if s[0] != '_gc_lock'],
                    G + [('_x', 'UNDF', None, True, 0)],
                    G + [('_pv_list_zone', 'COMMON', None, True, 8)],
                    [s if s[0] != '_buf' else ('_buf', 'COMMON', None, True, 4) for s in G],
                    G + [('_d', 'SECT', '__data', True, 0)],
                    G + [G[0]],
                    [s if s[0] != '_procdup' else ('_procdup', 'SECT', '__text', True, s[4] + 8) for s in G]):
            self.assertFalse(Q.symbol_gate(X, M, bad)['ok'])
        # the plan 926 object (no flush call) fails the 927 gate only on the missing name
        os.chdir(ROOT)
        N = obj_symbols(macho_obj.parse(open(Q.OBJ926[0], 'rb').read()))
        g = Q.symbol_gate(X, M, N)
        self.assertFalse(g['ok'])
        self.assertEqual(g['missing_undefined'], ['_flush_user_windows_to_stack'])
        self.assertEqual(g['extra_undefined'], [])

    def test_data_gate_and_verdict(self):
        secs = [['__TEXT', '__text', 2368], ['__DATA', '__data', 142]]
        ok = Q.data_gate(secs, {'__TEXT,__text': hex(V.TEXT0), '__DATA,__data': '0xf0111df8'})
        self.assertEqual(ok, dict(size_ok=True, placement_ok=True))
        self.assertFalse(Q.data_gate([['__TEXT', '__text', 2368], ['__DATA', '__data', 137]], {'__DATA,__data': '0xf0111df8'})['size_ok'])
        self.assertFalse(Q.data_gate(secs, {'__DATA,__data': '0xf0112000'})['placement_ok'])
        self.assertFalse(Q.data_gate(secs, None)['placement_ok'])
        sup = dict(status='supported', gates_ok=True, supported=True, text_data_supported=True, bss_only_unverified=False)
        self.assertEqual(Q.verdict(sup, ok)['status'], 'supported')
        r = Q.verdict(sup, dict(size_ok=True, placement_ok=False))
        self.assertEqual((r['status'], r['supported'], r['text_data_supported']), ('not supported', False, False))
        inv = dict(status='invalid', gates_ok=False, supported=False, text_data_supported=False, bss_only_unverified=False)
        self.assertEqual(Q.verdict(inv, dict(size_ok=False, placement_ok=False))['status'], 'invalid')
        bss = dict(status='text and data supported, bss unverified', gates_ok=True, supported=False, text_data_supported=True, bss_only_unverified=True)
        self.assertEqual(Q.verdict(bss, dict(size_ok=False, placement_ok=True))['status'], 'not supported')

    def test_diff_926_negative(self):
        os.chdir(ROOT)
        d = open(Q.OBJ926[0], 'rb').read()
        ob = macho_obj.parse(d)
        r = Q.diff_926((ob, d), (ob, d))                            # no insertion: must not pass
        self.assertFalse(r['ok'])
        self.assertFalse(r['inserted_ok'])
        self.assertTrue(r['data_equal'])
        t = [s for s in ob['sections'] if s['sectname'] == '__text'][0]
        v = Q.reloc_view(ob, t, d)
        self.assertEqual(len(v), 124)
        self.assertEqual(v[724][:2], ('WDISP30', ('ext', '_task_create', 0)))
        self.assertEqual(v[748][:2], ('LO10', ('sect', '__DATA,__data', 0)))
        self.assertEqual(Q.shift(696), 696)
        self.assertEqual(Q.shift(700), 708)

    def test_collect(self):
        ok = 'COLLECT FAILED\n   command 01 exit 1\n   EXPECT P927p01__L2_160__vm_unix.o missing, empty or not Mach-O\n'
        self.assertTrue(V.collect_fail_ok(ok, 1, Q.OUT))
        self.assertFalse(V.collect_fail_ok(ok.replace('P927p01', 'P926a00'), 1, Q.OUT))
        self.assertFalse(V.collect_fail_ok(ok + '   stage file set != manifest ([])\n', 1, Q.OUT))


if __name__ == '__main__':
    unittest.main(verbosity=2)
