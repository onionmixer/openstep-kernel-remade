#!/usr/bin/env python3
"""synthetic tests of the pure parts of m5_sparc_triage.py (plan 818)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_triage as T


class X(unittest.TestCase):
    def test_m2_extent(self):
        e = [0x100, 0x140, 0x200]
        self.assertEqual(T.m2_extent(e, 0x140), (0xc0, 1))
        self.assertEqual(T.m2_extent(e, 0x120), (None, None))
        self.assertEqual(T.m2_extent(e, 0x200), (None, None))   # last entry: no next

    def test_function_flags(self):
        f = dict(byte_differences=0, refs_differ=2, verdict='DIFF')
        self.assertEqual(T.function_flags(8, 8, 8, f), dict(placed=True, bytes_differ=False, refs_differ=True, inconclusive=False,
                                                             size_differs_symbol=False, size_differs_m2=False))
        g = dict(byte_differences=0, refs_differ=0, verdict='DIFF')            # dependency-only DIFF
        self.assertTrue(T.function_flags(8, 12, None, g)['inconclusive'])
        self.assertIsNone(T.function_flags(8, 12, None, g)['size_differs_m2'])
        self.assertEqual(T.function_flags(8, 8, 8, None), dict(placed=False))

    def test_object_flags(self):
        mk = lambda b, r, i: dict(flags=dict(placed=True, bytes_differ=b, refs_differ=r, inconclusive=i))
        self.assertEqual(T.object_flags([mk(0, 1, 0)], [], 0)['refs_only'], True)
        self.assertEqual(T.object_flags([mk(0, 0, 1)], [], 0)['inconclusive_only'], True)
        self.assertEqual(T.object_flags([mk(0, 0, 0), dict(flags={})], [], 1)['unresolved_only'], True)
        self.assertEqual(T.object_flags([mk(0, 0, 0)], [], 0)['unresolved_only'], False)
        o = T.object_flags([mk(1, 1, 1), dict(flags={})], ['_x'], 2)
        self.assertEqual((o['code_bytes_differ'], o['refs_only'], o['definitions_differ'], o['unplaced_functions']), (True, False, True, 1))


if __name__ == '__main__':
    unittest.main()
