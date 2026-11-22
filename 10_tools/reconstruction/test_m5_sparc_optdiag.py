#!/usr/bin/env python3
"""synthetic tests of m5_sparc_optdiag.py (plan 844)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_optdiag as D


class T(unittest.TestCase):
    T0 = ['/bin/cc', '-arch', 'sparc', '-fwritable-strings', '-g', '-O2', '-fno-omit-frame-pointer', '-c', 'src/src/x.c', '-o', 'stage/V815__L2_1__x.o']

    def test_forms(self):
        t = self.T0
        self.assertEqual(D.form_tokens(t, 'o0'), t[:7] + ['-v'] + t[7:])
        self.assertEqual(D.form_tokens(t, 'o3'), t[:7] + ['-v', '-fno-schedule-insns', '-fno-schedule-insns2'] + t[7:])
        self.assertEqual(D.form_tokens(t, 'o5'), t[:4] + ['-O2', '-fno-omit-frame-pointer', '-v'] + t[7:])
        for f in D.FORMS:
            u = D.form_tokens(t, f)
            self.assertEqual([x for x in u if x not in D.FLAGS and x != '-v' and x != '-g'], [x for x in t if x != '-g'])   # nothing else
        with self.assertRaises(AssertionError):                       # the triple twice
            D.form_tokens(t + ['-g', '-O2', '-fno-omit-frame-pointer'], 'o1')
        with self.assertRaises(AssertionError):                       # the triple absent
            D.form_tokens([x for x in t if x != '-O2'], 'o1')
        self.assertEqual(D.outname('o4', t), 'D844_o4__V815__L2_1__x.o')

    def test_lines(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        cwd = os.getcwd()
        os.chdir(here)
        try:
            L = D.lines()
        finally:
            os.chdir(cwd)
        self.assertEqual(len(L), 16)
        self.assertEqual(len(set(x[3] for x in L)), 16)
        for src, form, u, on in L:
            self.assertEqual(u[u.index('-o') + 1], 'stage/' + on)
            self.assertIn('src/' + src, u)

    def test_cc1_line(self):
        self.assertIsNone(D.cc1_line('a\nb'))
        self.assertEqual(D.cc1_line('x\n /lib/sparc/cc1obj -quiet -O2\ny'), ' /lib/sparc/cc1obj -quiet -O2')


if __name__ == '__main__':
    unittest.main()
