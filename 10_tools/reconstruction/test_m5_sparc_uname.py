#!/usr/bin/env python3
"""synthetic test of the edit of m5_sparc_uname.py (plan 838)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_uname as U


class T(unittest.TestCase):
    def test_edit(self):
        L = ['x'] * 50 + [U.FIRST] + ['c'] * 24 + [U.LAST, '}']
        n = U.edit('\n'.join(L)).split('\n')
        self.assertEqual(n, ['x'] * 50 + [U.NEW, '}'])
        with self.assertRaises(AssertionError):
            U.edit('\n'.join(['x'] * 77))


if __name__ == '__main__':
    unittest.main()
