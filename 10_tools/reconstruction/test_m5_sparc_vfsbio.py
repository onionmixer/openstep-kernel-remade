#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_vfsbio.py (plan 854), the edit on the 07 file."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_vfsbio as V


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.src = open(os.path.join(here, '07_kernel', V.SRC), encoding='latin1').read()

    def test_edit(self):
        L = self.src.split('\n')
        n = V.edit(self.src).split('\n')
        self.assertEqual(len(n), len(L) + 2)
        self.assertEqual(n[:159], L[:159])                       # lines 1-159 unchanged
        self.assertEqual((n[159], n[321]), (V.OPEN, V.CLOSE))
        self.assertEqual(n[160:321], L[159:320])                 # lines 160-320 inside the guard, unchanged
        self.assertEqual(n[322:], L[320:])                       # the rest unchanged
        inside = '\n'.join(n[160:321])
        for f in ('vnStartRead(vp', 'vnCleanBuffer(bp)', 'vnReadAhead(vp, rablkno', 'breadDirect(vp, page'):
            self.assertIn(f, inside)
        self.assertEqual(sum('plan 854 (SPARC)' in l for l in n), 2)

    def test_edit_rejects(self):
        L = self.src.split('\n')
        with self.assertRaises(AssertionError):                  # a boundary line moved
            V.edit('\n'.join(L[:150] + L[151:]))
        with self.assertRaises(AssertionError):                  # a name outside the range
            V.edit(self.src + '\n/* breadDirect */')
        with self.assertRaises(AssertionError):
            V.edit(self.src.replace('bwrite(bp)\n', 'bwrite(bp) \n', 1))

    def test_symbol_gate(self):
        ctrl = [(n, 'SECT') for n in ['_a', '_b'] + V.FUNCS] + [('_c1', 'COMMON'), ('_c2', 'COMMON')] + \
               [(n, 'UNDF') for n in ['_x'] + V.UNDEF_GONE]
        good = [('_a', 'SECT'), ('_b', 'SECT'), ('_c1', 'COMMON'), ('_c2', 'COMMON'), ('_x', 'UNDF')]
        self.assertTrue(V.symbol_gate(ctrl, good)['ok'])
        for bad in (good + [('_breadDirect', 'SECT')], good[1:], good[:2] + good[3:], good + [('_page_size', 'UNDF')],
                    good + [('_y', 'UNDF')], good + [('_z', 'INDR')], good + [('_a', 'SECT')]):
            self.assertFalse(V.symbol_gate(ctrl, bad)['ok'], bad)
        self.assertFalse(V.symbol_gate([y for y in ctrl if y[0] != '_breadDirect'], [y for y in good])['ok'])

    def test_cbi_now_and_tally(self):                            # plan 855
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        nv = dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='NOT_MATCH'))
        self.assertEqual(V.cbi_now(['a.o'], 'm.o', nv, 'n.o'), {'a.o', 'm.o', 'n.o'})
        for bad in (dict(nv, classification=None), dict(nv, l1=dict(verdict='OBJECT_MATCH'))):
            with self.assertRaises(AssertionError):
                V.cbi_now(['a.o'], 'm.o', bad, 'n.o')
        with self.assertRaises(AssertionError):                  # nfs_vnodeops already in the set
            V.cbi_now(['n.o'], 'm.o', nv, 'n.o')
        v = {'a.o': 'NOT_MATCH', 'm.o': 'NOT_MATCH', 'n.o': 'NOT_MATCH', 's.o': 'NOT_MATCH', 'x.o': 'NOT_MATCH', 'b.o': 'NOT_MATCH'}
        c848, c850 = {'s.o': ['NOT_MATCH', 'OBJECT_MATCH']}, {'x.o': ['NOT_MATCH', 'OBJECT_MATCH']}
        full = MM.tally(N.apply_changes(v, [c848, c850]), V.cbi_now(['a.o'], 'm.o', nv, 'n.o'), set())
        self.assertEqual(full, dict(OBJECT_MATCH=2, CODE_BSS_INFERRED=3, L1_RESOLVED_MATCH=0, remaining=1, total=6))
        self.assertNotEqual(MM.tally(N.apply_changes(v, [c848]), V.cbi_now(['a.o'], 'm.o', nv, 'n.o'), set()), full)
        self.assertNotEqual(MM.tally(N.apply_changes(v, [c848, c850]), {'a.o', 'm.o'}, set()), full)   # the plan 853 class left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, [c848, c850, c850])


if __name__ == '__main__':
    unittest.main()
