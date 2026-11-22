#!/usr/bin/env python3
"""synthetic tests of the pure parts of m3_sparc_config.py (plan 813)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_sparc_config as C


class T(unittest.TestCase):
    def test_rename(self):
        self.assertEqual(C.rename('RUN /bin/cc -c a.c -o stage/W809__L2_1__a.o', 'W809__'), 'RUN /bin/cc -c a.c -o stage/T813__L2_1__a.o')
        self.assertEqual(C.rename('EXPECT S811__L2_2__b.o', 'S811__'), 'EXPECT T813__L2_2__b.o')
        self.assertEqual(C.rename('RUN /bin/cc -M a.c', 'W809__'), 'RUN /bin/cc -M a.c')
        with self.assertRaises(AssertionError):
            C.rename('W809__ W809__', 'W809__')

    def test_target_of(self):
        self.assertEqual(C.target_of('stage/T813__L2_073__thread.o'), 'thread')
        self.assertEqual(C.target_of('T813__L2_074__sched_prim.o'), 'sched_prim')
        self.assertIsNone(C.target_of('T813__L2_075__thread_swap.o'))

    def test_imports(self):
        self.assertEqual(C.imports('#import <a.h>\n # include "b.h"\n/* #import <c.h> */x\n'), ['a.h', 'b.h'])
        self.assertEqual(C.imports('#define X 1\n'), [])


if __name__ == '__main__':
    unittest.main()
