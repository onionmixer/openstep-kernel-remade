#!/usr/bin/env python3
"""synthetic tests of the pure parts of m5_sparc_l1resolve.py (plan 826)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_l1resolve as X


class RuleA(unittest.TestCase):
    def test_section_state(self):
        k = '__DATA,__data'
        self.assertEqual(X.section_state(dict(byte_differences=0, refs_differ=0, refs_unverified=0), [], k), 'ok')
        self.assertEqual(X.section_state(dict(byte_differences=3, refs_differ=0, refs_unverified=0), [], k), 'fail')
        self.assertEqual(X.section_state(dict(byte_differences=0, refs_differ=1, refs_unverified=0), [], k), 'fail')
        self.assertEqual(X.section_state(dict(byte_differences=0, refs_differ=0, refs_unverified=2), [], k), 'other')
        self.assertEqual(X.section_state(dict(byte_differences=0, refs_differ=0, refs_unverified=0), [k + ': unverified'], k), 'other')
        self.assertEqual(X.section_state(dict(placement='zero-fill'), [], k), 'other')        # no comparable bytes

    def test_rule_a(self):
        self.assertEqual(X.rule_a(['fail', 'ok']), 1)
        self.assertIsNone(X.rule_a(['ok', 'ok']))
        self.assertIsNone(X.rule_a(['fail', 'fail']))
        self.assertIsNone(X.rule_a(['ok', 'other']))                                            # the other must fail


class RuleB(unittest.TestCase):
    def j(self, lo_v, hi_v, content='equal', hf=0x3c03f2, sc=False):
        return dict(lo=dict(lit=[2, lo_v], scattered=sc), hi=dict(lit=[2, hi_v], scattered=False), content=content, hi_field=hf)

    def test_witness(self):
        x = dict(lit=[2, 0xb58], field=0x3c03f2, scattered=False)
        self.assertEqual(X.rule_b(x, [self.j(0xb58, 0xb58)])[0], True)
        self.assertEqual(X.rule_b(x, [self.j(0xb58, 0xb58, content='differs')])[0], False)
        self.assertEqual(X.rule_b(dict(x, field=0x3c03f3), [self.j(0xb58, 0xb58)])[0], False)
        self.assertEqual(X.rule_b(dict(x, scattered=True), [self.j(0xb58, 0xb58)])[0], False)

    def test_same_high_bits_different_value(self):                       # codex counterexample: witness LO10 V differs
        x = dict(lit=[2, 0x1000], field=0x8, scattered=False)
        self.assertEqual(X.rule_b(x, [self.j(0x1010, 0x1000, hf=0x8)]), (False, 'no witness join with the same target and value', None))

    def test_other_section(self):
        x = dict(lit=[3, 0xb58], field=0x3c03f2, scattered=False)
        self.assertEqual(X.rule_b(x, [self.j(0xb58, 0xb58)])[0], False)


if __name__ == '__main__':
    unittest.main()
