#!/usr/bin/env python3
"""Synthetic tests of the plan 809 command construction and error classification."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_sparc_wide as M

BASE = 'RUN /bin/cc -arch i386 -static %s -DKERNEL -Isrc/generated -g -O3 -fno-omit-frame-pointer -c src/src/kern/x.c -o stage/L2_001__x.o'


class Lines(unittest.TestCase):
    def test_kernel(self):
        s = M.sparc_line((BASE % '-fwritable-strings').split(), False, 'stage/W809__L2_001__x.o')
        self.assertIn(' -arch sparc ', s)
        self.assertIn(' -g -O2 -fno-omit-frame-pointer ', s)
        self.assertIn(' -fwritable-strings ', s)
        self.assertTrue(s.endswith(' -o stage/W809__L2_001__x.o'))

    def test_kernel_needs_ws(self):
        with self.assertRaises(AssertionError):
            M.sparc_line((BASE % '').split(), False, 'stage/o.o')

    def test_driverkit(self):
        s = M.sparc_line((BASE % '-fwritable-strings').split(), True, 'stage/o.o')
        self.assertNotIn('-fwritable-strings', s)
        self.assertIn(' -g -O3 -fno-omit-frame-pointer ', s)
        s2 = M.sparc_line((BASE % '-fwritable-strings').split(), True, 'stage/o.o', keep_ws=True)
        self.assertIn(' -fwritable-strings ', s2)
        self.assertEqual(M.sparc_line((BASE % '').split(), True, 'stage/o.o').count('-O3'), 1)

    def test_dep_line(self):
        s = M.sparc_line((BASE % '-fwritable-strings').split(), False, 'stage/W809__L2_001__x.o')
        d = M.dep_line(s)
        self.assertTrue(d.endswith(' -M src/src/kern/x.c'))
        self.assertNotIn(' -o ', d)
        self.assertNotIn(' -c ', d)


class Errors(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(M.classify_error('src/src/machdep/machine/pmap.h:34: #error architecture not supported'), 'error directive')
        self.assertEqual(M.classify_error('src/src/bsd/machine/spl.h:11: bsd/sparc/spl.h: No such file or directory'), 'missing file')
        self.assertEqual(M.classify_error('src/src/driverkit/memcpy.c:21: invalid operand for asm'), 'assembly or target syntax')
        self.assertEqual(M.classify_error('src/src/kern/x.c:5: parse error before `foo\''), 'other error')
        self.assertIsNone(M.classify_error('src/src/kern/x.c:5: warning: unused variable'))
        self.assertIsNone(M.classify_error('In file included from src/src/kern/x.c:3:'))


if __name__ == '__main__':
    unittest.main()
