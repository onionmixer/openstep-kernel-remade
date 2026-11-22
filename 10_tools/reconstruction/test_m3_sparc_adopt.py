#!/usr/bin/env python3
"""synthetic tests of the pure parts of m3_sparc_adopt.py (plan 815)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_sparc_adopt as A


class T(unittest.TestCase):
    def test_rename(self):
        self.assertEqual(A.rename('RUN /bin/cc -c a.c -o stage/U814__L2_1__a.o'), 'RUN /bin/cc -c a.c -o stage/V815__L2_1__a.o')
        self.assertEqual(A.rename('RUN /bin/cc -M a.c'), 'RUN /bin/cc -M a.c')
        with self.assertRaises(AssertionError):
            A.rename('U814__ U814__')

    def test_imports(self):
        self.assertEqual(A.imports('#import <a.h>\n#include "b.h"\n#define X 1\n'), ['a.h', 'b.h'])


if __name__ == '__main__':
    unittest.main()
