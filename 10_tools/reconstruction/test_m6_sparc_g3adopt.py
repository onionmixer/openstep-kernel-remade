#!/usr/bin/env python3
"""tests of m6_sparc_g3adopt.py (plan 1057)."""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m6_sparc_g3adopt as T
import stage_sparc as SS


class G3A(unittest.TestCase):
    def setUp(self):
        os.chdir(T.ROOT)

    def test_lines(self):
        r, e = T.lines_now()
        b = T.B.split(*T.BASE_CMD)[0]
        self.assertEqual((len(r), len(e)), (644, 323))
        self.assertEqual([x.replace(T.PREFIX, T.BASE_PREFIX) for x in r[:640]], b)
        self.assertFalse([x for x in r + e if T.BASE_PREFIX in x or 'P1056' in x])
        self.assertTrue(all(' -O3 ' in x and ' -arch sparc ' in x for x in r[640:]))

    def test_tables(self):
        self.assertEqual({k: v[0] for k, v in SS.ADD_1057.items()}, dict(T.G.ADDED))
        self.assertFalse(set(SS.ADD_1057) & (set(SS.ADD_07) | set(SS.MAIN_07) | set(SS.SPARC_C)))
        self.assertEqual(SS.PS1057, T.G.added_sha())

    def test_judge_names(self):
        J = T.G.judge_module('01', 'pub')
        self.assertEqual(J.rid('01'), T.G3_RID)
        self.assertEqual(sorted(T.OUTNAME.values()), ['V1057__L2_224__IOTokenRing.o', 'V1057__L2_240__SCSIDiskThread.o'])


if __name__ == '__main__':
    unittest.main()
