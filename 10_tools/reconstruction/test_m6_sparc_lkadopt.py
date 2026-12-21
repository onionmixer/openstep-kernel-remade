#!/usr/bin/env python3
"""test_m6_sparc_lkadopt.py -- plan 1052: tests of m6_sparc_lkadopt.py (the derived lines against both donor command files, names, the run
integrity with RUNIN lines, the judgement on m3p1052-cc, negative cases)."""
import os, shutil, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m6_sparc_lkadopt as A
import m6_sparc_lkp as K

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)

    def test_names(self):
        self.assertEqual(list(A.UNITS), list(K.UNITS))
        self.assertEqual(A.OUTNAME, {'NXSpinLock': 'V1052__L2_212__NXSpinLock.o', 'NXConditionLock': 'V1052__L2_213__NXConditionLock.o',
                                     'NXLock': 'V1052__L2_214__NXLock.o'})
        self.assertEqual(A.LV, 'O2')
        self.assertEqual(A.STAGE_N, (958, 76, 76, 12))

    def test_lines(self):
        r, e = A.lines_now()
        self.assertEqual((len(r), len(e)), (630, 316))
        b = [l.rstrip('\n') for l in open(A.BASE_CMD[0]) if l.startswith('RUN ')]
        self.assertEqual([x.replace('V1052__', 'V1049__') for x in r[:624]], b)
        self.assertEqual(sum('V1052__' in x for x in r[:624]), 313)
        p = [l.rstrip('\n') for l in open(A.PROBE_CMD[0]) if l.startswith('RUNIN ')]
        o2 = [x for x in p if ' -O2 ' in x]
        self.assertEqual(len(o2), 6)
        for j, u in enumerate(A.UNITS):
            self.assertEqual(r[624 + 2 * j], o2[2 * j])
            self.assertEqual(r[625 + 2 * j], o2[2 * j + 1].replace(K.out('01', u, 'O2'), A.OUTNAME[u]))
        self.assertEqual(e[313:], ['EXPECT ' + A.OUTNAME[u] for u in A.UNITS])
        self.assertTrue(all(x.startswith('RUNIN src/src/driverkit/libDriver ') for x in r[624:]))

    def test_pinned(self):
        keep = A.PROBE_CMD
        try:
            A.PROBE_CMD = (keep[0], '0' * 64)
            with self.assertRaises(AssertionError):
                A.lines_now()
        finally:
            A.PROBE_CMD = keep

    def test_integrity(self):
        c, names = A.integrity(A.RUN, A.STAGE)
        self.assertTrue(all(c.values()), c)
        self.assertEqual((len(A.run_lines(A.RUN)), len(names)), (630, 316))
        c2, _ = A.integrity(A.BASE_RUN, A.STAGE)                     # the wrong stage for the base run
        self.assertFalse(c2['inputs_are_stage'])

    def test_compare(self):
        tmp = tempfile.mkdtemp(prefix='t1052', dir='scratch/p1052')
        try:
            ok = A.cmd_compare(os.path.join(tmp, 'c.json'))
        finally:
            shutil.rmtree(tmp)
        self.assertTrue(ok)


if __name__ == '__main__':
    unittest.main()
