#!/usr/bin/env python3
"""synthetic test of the composed STABS line map of m5_sparc_specvn.py (plan 848)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_specvn as S
import common_18334 as C


class T(unittest.TestCase):
    def test_line_map(self):
        main = ['l%d' % i for i in range(1, 300)]
        old = main[240:247]
        new = ['n%d' % i for i in range(1, 7)]
        staged = main[:240] + C.wrap(old, new, 's01', 848) + main[247:]
        mp = S.line_map('\n'.join(staged))
        # s01 = main[:240] + new + [padding] + main[247:]
        s01 = main[:240] + new + ['pad'] + main[247:]
        V = C.view('\n'.join(staged)).split('\n')
        for n, p in mp.items():
            self.assertEqual(s01[p - 1], V[[k for k, m in enumerate(C.view_lines('\n'.join(staged)), 1) if m == n][0] - 1], (n, p))
        self.assertEqual(mp[240], 240)                 # before the wrapper
        self.assertEqual(mp[250], 241)                 # the first 183.34 line
        self.assertEqual(mp[257], 248)                 # the first main line after the wrapper, past the padding line
        self.assertNotIn(247, mp.values())             # the padding line has no staged counterpart
        self.assertNotIn(241, mp)                      # the #if line has no view counterpart


if __name__ == '__main__':
    unittest.main()
