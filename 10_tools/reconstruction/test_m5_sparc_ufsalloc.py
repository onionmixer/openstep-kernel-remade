#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_ufsalloc.py (plan 862)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_ufsalloc as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, U.MAIN), encoding='latin1') as f:
            self.main = f.read()
        with open(os.path.join(here, U.M68K), encoding='latin1') as f:
            self.m68k = f.read()

    def test_edit(self):
        n = U.edit(self.main, self.m68k).split('\n')
        m = self.m68k.split('\n')
        L = self.main.split('\n')
        self.assertEqual(len(n) - 1, 1478)
        diff = [i for i in range(len(n)) if n[i] != m[i]]
        self.assertEqual(len(diff), 64)
        self.assertEqual([l for l in n if U.MARK not in l], L)                       # unmarked lines are the 07 file
        self.assertFalse(any('m68k' in l for l in n))
        self.assertEqual(sum(l.startswith('#if\tsparc') for l in n), 10)
        self.assertEqual(sum(l.startswith('#ifndef\tsparc') for l in n), 2)

    def test_rejects(self):
        with self.assertRaises(AssertionError):                                     # the 07 file changed
            U.edit(self.main.replace('\n', '\n ', 1), self.m68k)
        with self.assertRaises(AssertionError):                                     # a marked line dropped
            m = self.m68k.split('\n')
            k = [i for i, l in enumerate(m) if U.M68K_MARK in l][3]
            U.edit(self.main, '\n'.join(m[:k] + m[k + 1:]))
        with self.assertRaises(AssertionError):                                     # an m68k word left over
            U.edit(self.main, self.m68k.replace('#if\tm68k', '#if\tmc68k', 1))
        with self.assertRaises(AssertionError):                                     # an m68k word left in a comment
            U.edit(self.main, self.m68k.replace('on m68k', 'for m68k', 1))

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_verify_and_swap_cg', 'SECT', '__text', True, 0), ('_k', 'SECT', '__const', False, 0),
                ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0), ('_byte_swap_cylgroup', 'UNDF', None, True, 0)]
        good = [('_a', 'SECT', '__text', True, 88), ('_k', 'SECT', '__const', False, 0), ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        bads = [good + [('_verify_and_swap_cg', 'SECT', '__text', True, 0)], good[1:], good + [('_a', 'SECT', '__text', True, 0)],
                [('_a', 'SECT', '__text', False, 0)] + good[1:], [good[0], ('_k', 'SECT', '__const', True, 0)] + good[2:],
                [good[0], ('_k', 'SECT', '__const', False, 4)] + good[2:], good[:2] + [('_c', 'COMMON', None, True, 4)] + good[3:],
                good + [('_y', 'UNDF', None, True, 0)], good[:3], good + [('_z', 'SECT', '__bss', True, 0)],
                good + [('_byte_swap_cylgroup', 'UNDF', None, True, 0)]]
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_changes_863(self):                                  # plan 863: plans 848 ... 861 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_863()
        self.assertEqual([sorted(c) for c in ch], [['V815__L2_307__spec_vnodeops.o'], ['V815__L2_086__xdr_mem_118.o'], ['V815__L2_151__vfs_bio.o'],
                                                   ['V815__L2_158__ufs_vnodeops.o'], ['V815__L2_308__ufs_dir.o'], ['V815__L2_156__ufs_inode.o']])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:5]))          # plan 861 left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[5:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')

    def test_classify(self):                                     # plan 863 (D208)
        d = dict(verdict='NOT_MATCH', reasons=['__TEXT,__const: unverified'], placements={})
        e = dict(verdict='OBJECT_MATCH', reasons=[], placements={'__TEXT,__const': hex(U.CONST_EXPECTED)})
        c = {'a': dict(verdict='NOT_MATCH', reasons=['x'], placements={}), 'b': dict(verdict='NOT_MATCH', reasons=['x'], placements={})}
        self.assertEqual(U.classify(d, e, c), ('OBJECT_MATCH', {'__TEXT,__const': hex(U.CONST_EXPECTED)}))
        self.assertEqual(U.classify(dict(verdict='OBJECT_MATCH', reasons=[], placements={}), None, {}), ('OBJECT_MATCH', None))
        self.assertEqual(U.classify(d, None, c)[0], 'NOT_MATCH')                                   # no explicit result
        self.assertEqual(U.classify(d, dict(e, placements={'__TEXT,__const': '0x1'}), c)[0], 'NOT_MATCH')   # another place
        self.assertEqual(U.classify(d, dict(e, reasons=['y']), c)[0], 'NOT_MATCH')
        self.assertEqual(U.classify(d, e, dict(c, a=dict(verdict='OBJECT_MATCH', reasons=[], placements={})))[0], 'NOT_MATCH')   # a control matches
        self.assertEqual(U.classify(d, e, {})[0], 'NOT_MATCH')                                      # no controls
        self.assertEqual(U.classify(dict(d, reasons=['__TEXT,__text: fail']), e, c)[0], 'NOT_MATCH')   # another default reason


if __name__ == '__main__':
    unittest.main()
