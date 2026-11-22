#!/usr/bin/env python3
"""Synthetic tests of rule A (plan 805.2 step 4)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_functions_ext as M

# rows: 0 ret, 1 restore (slot), 2 candidate, 3 nop, 4 ba,a, 5 candidate, 6 data, 7 candidate
K = ['ret', None, None, None, 'ba,a', None, None, None]
INV = [False, False, False, False, False, False, True, False]
OK = dict(entries={0}, invalid=INV, pointed={2, 5, 7}, K=K, tab_last=set(), branch_targets=set(), slots={1}, conts=set())


def fails(i, **kw):
    a = dict(OK, **kw)
    return M.rule_a_failures(i, a['entries'], a['invalid'], a['pointed'], a['K'], a['tab_last'], a['branch_targets'], a['slots'], a['conts'])


class RuleA(unittest.TestCase):
    def test_accepted(self):
        self.assertEqual(fails(2), [])        # after the slot of ret
        self.assertEqual(fails(5), [])        # after ba,a
        self.assertEqual(fails(7), [])        # after a data row

    def test_each_condition(self):
        self.assertEqual(fails(2, pointed={5}), [1])
        self.assertEqual(fails(2, entries={0, 2}), [2])
        self.assertEqual(fails(2, invalid=[False, False, True] + INV[3:]), [3])
        self.assertEqual(fails(3, pointed={3}), [4])                     # after a nop: may fall in
        self.assertEqual(fails(2, branch_targets={2}), [5])
        self.assertEqual(fails(2, slots={1, 2}), [6])
        self.assertEqual(fails(2, conts={2}), [6])

    def test_table_end(self):
        self.assertEqual(fails(3, pointed={3}, tab_last={2}), [])

    def test_flow_sets(self):
        W = [0x40000003, 0x01000000, 0x00000008, 0x01000000, 0x30800001, 0x01000000]   # call +3; nop; unimp 8; nop; ba,a; nop
        code = M.Code(W, [False] * 6, {}, unimp=[2], base=0x1000)
        bt, slots, conts = M.flow_sets(code, {2})
        self.assertEqual(conts, {3})          # structure-return metadata moves the continuation
        self.assertIn(1, slots)
        self.assertNotIn(5, slots)            # ba,a does not execute its slot
        self.assertIn(5, bt)


if __name__ == '__main__':
    unittest.main()
