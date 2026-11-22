#!/usr/bin/env python3
"""synthetic tests of the pure parts of m5_sparc_probe.py (plan 821)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P


class Edits(unittest.TestCase):
    def test_line_and_insert(self):
        t = 'a\nb\nc\nd'
        e = [('line', 'f', 2, 'b', 'B', None), ('ins', 'f', 1, 'a', 'x'), ('line', 'f', 4, 'd', 'D', 3)]
        self.assertEqual(P.apply_edits(t, e, 'sparc'), 'a\nx\nB\nc\nD')
        with self.assertRaises(AssertionError):                       # m68k line 3 is 'c', not 'd'
            P.apply_edits(t, e, 'm68k')

    def test_anchor_checks(self):
        with self.assertRaises(AssertionError):
            P.apply_edits('a\nb', [('line', 'f', 1, 'b', 'B', None)], 'sparc')
        with self.assertRaises(AssertionError):                       # not unique as a full line
            P.apply_edits('b\nb', [('line', 'f', 1, 'b', 'B', None)], 'sparc')

    def test_block(self):
        t = 'x\n1\n2\ny'
        self.assertEqual(P.apply_edits(t, [('block', 'f', 2, ['1', '2'], ['2', '1', '0'], None)], 'x86'), 'x\n2\n1\n0\ny')
        self.assertEqual(P.apply_edits('q\n1\n2', [('block', 'f', 2, ['9'], ['n'], ['1', '2'])], 'm68k'), 'q\nn')
        with self.assertRaises(AssertionError):
            P.apply_edits(t, [('block', 'f', 3, ['1', '2'], ['z'], None)], 'x86')

    def test_variant_texts(self):
        self.assertEqual(len(P.VARIANTS), 17)
        self.assertEqual([P.VARIANTS['v%02d' % k][0] for k in range(12, 17)], ['V9.1', 'V9.2', 'V9.3', 'V9.4', 'V9.5'])
        e = P.VARIANTS['v13'][1][0]
        self.assertEqual(e[4], ['\tstruct timeval tv;', '\tstruct vattr vattr;', '\ttime_t times[2];'])   # V9.2 = (tv,vattr,times)
        self.assertNotIn('m68k', P.VARIANTS['v08'][3])


class Cmd(unittest.TestCase):
    def test_compile_line_and_run_line(self):
        L = ['RUN /bin/cc -M src/src/a/b.c', 'RUN /bin/cc -g -c src/src/a/b.c -o stage/X__b.o', 'RUN /bin/cc -c src/src/a/bb.c -o stage/Y.o']
        i, t = P.compile_line(L, 'src/a/b.c')
        self.assertEqual(i, 1)
        on = P.outname('v03', t)
        self.assertEqual(on, 'p821_v03__X__b.o')
        self.assertEqual(P.run_line(t, on), 'RUN /bin/cc -g -c src/src/a/b.c -o stage/p821_v03__X__b.o')
        self.assertEqual(P.rid('m68k', 'v03'), 'm5p821-m68k-v03')


class Verdicts(unittest.TestCase):
    def f(self, st, bd=0, rd=0, ru=(), ds=()):
        return dict(status=st, byte_differences=bd, refs_differ=rd, refs_unverified=list(ru), data_sections_unverified=list(ds))

    def test_status_worse(self):
        self.assertEqual(P.status(8, 8, 'MATCH'), 'same')
        self.assertEqual(P.status(8, 12, 'MATCH'), 'size-differs')      # a shortened MATCH is not same
        self.assertEqual(P.status(8, None, 'MATCH'), 'unknown')
        self.assertTrue(P.worse(self.f('same'), self.f('size-equal-DIFF', 1)))
        self.assertTrue(P.worse(self.f('size-equal-DIFF', 1), self.f('size-equal-DIFF', 2)))
        self.assertFalse(P.worse(self.f('size-equal-DIFF', 2), self.f('size-equal-DIFF', 1)))

    def test_supports(self):
        b = self.f('size-equal-DIFF', 4, ru=['x'])
        self.assertTrue(P.supports(self.f('same'), b))
        self.assertTrue(P.supports(self.f('size-equal-MATCH_UNVERIFIED', ru=['x']), b))
        self.assertFalse(P.supports(self.f('size-equal-MATCH_UNVERIFIED', ru=['x', 'y']), b))   # new uncertainty
        self.assertFalse(P.supports(self.f('size-equal-MATCH_UNVERIFIED', ds=['3']), b))
        self.assertFalse(P.supports(self.f('size-equal-DIFF', 1), b))


if __name__ == '__main__':
    unittest.main()
