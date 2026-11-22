#!/usr/bin/env python3
"""Synthetic tests of the plan 799 order rule (plan 799.2 step 4 (g)); every case satisfies the other conditions."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_data_order as M

TP, TO, TQ, TX = ('tok', 'P'), ('tok', 'O'), ('tok', 'Q'), ('tok', 'X')
POS = {TP: 100, TO: 200, TQ: 300}
S, CAP = 0x1010, 0x1004          # start s and P + gap(P)
YES = lambda: True


def acc(s=S, O=TO, tp=TP, tq=TQ, pos=POS, cap=CAP, gap=YES, sect=True):
    return M.order_accept(s, O, tp, tq, pos, cap, gap, sect)


class OrderRule(unittest.TestCase):
    def test_accept(self):
        self.assertEqual(acc(), (True, 'order'))

    def test_o_equal_q_or_p_rejected(self):
        self.assertEqual(acc(O=TQ), (False, 'order outside'))
        self.assertEqual(acc(O=TP), (False, 'order outside'))

    def test_neighbours(self):
        self.assertEqual(acc(tp=None)[0], False)                    # absent or pending
        self.assertEqual(acc(tq=None)[0], False)
        self.assertEqual(acc(tq=TX), (False, 'neighbour unpositioned'))
        self.assertEqual(acc(O=TX), (False, 'O unpositioned'))

    def test_order_outside(self):
        self.assertEqual(acc(pos={TP: 100, TO: 400, TQ: 300}), (False, 'order outside'))

    def test_inside_gap(self):
        self.assertEqual(acc(s=0x1000), (False, 'inside P gap'))
        self.assertEqual(acc(cap=None), (False, 'inside P gap'))

    def test_underestimated_gap_is_accepted(self):
        # documents the limit of plan 799.3: a foreign interior reference beyond an underestimated gap is accepted
        self.assertEqual(acc(s=0x1008, cap=0x1004), (True, 'order'))

    def test_gap_and_section(self):
        self.assertEqual(acc(gap=lambda: False), (False, 'gap not monotone'))
        self.assertEqual(acc(sect=False), (False, 'section order'))

    def test_gap_monotone(self):
        self.assertTrue(M.gap_monotone([100, 200, 200, 300], 100, 300))
        self.assertFalse(M.gap_monotone([200, 150], 100, 300))      # a later start of an earlier object
        self.assertFalse(M.gap_monotone([400], 100, 300))           # outside the bounds (e.g. a biased base)
        self.assertFalse(M.gap_monotone([None], 100, 300))          # unpositioned owner
        self.assertFalse(M.gap_monotone([], None, 300))

    def test_cap_whole_word(self):
        self.assertTrue(M.inside(0x1000, 0x1004))
        self.assertFalse(M.inside(0x1004, 0x1004))
        self.assertFalse(M.inside(0x1002, 0x1004))


if __name__ == '__main__':
    unittest.main()
