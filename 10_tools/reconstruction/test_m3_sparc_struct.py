#!/usr/bin/env python3
"""synthetic tests of the pure parts of m3_sparc_struct.py (plan 814)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_sparc_struct as S


class T(unittest.TestCase):
    def test_edit_line(self):
        t = 'a\n    tvalspec_t\t\tdeadline;\nb\n'
        self.assertEqual(S.edit_line(t), 'a\n    unsigned long long\tdeadline;\nb\n')
        with self.assertRaises(AssertionError):
            S.edit_line('a\n')
        with self.assertRaises(AssertionError):
            S.edit_line(t + t)

    def test_status(self):
        self.assertEqual(S.status(8, 8, 'MATCH'), 'same')
        self.assertEqual(S.status(8, 8, 'DIFF'), 'size-equal-DIFF')
        self.assertEqual(S.status(8, 12, 'MATCH'), 'size-differs')
        self.assertEqual(S.status(8, 8, None), 'unknown')

    def test_worse(self):
        self.assertTrue(S.worse('same', 'size-equal-DIFF'))
        self.assertFalse(S.worse('size-differs', 'same'))
        self.assertFalse(S.worse('same', 'same'))


if __name__ == '__main__':
    unittest.main()
