#!/usr/bin/env python3
"""test_m5_sparc_dfadopt.py -- plan 1047: tests of m5_sparc_dfadopt.py (the derived lines, the name check on the m3p1044-cc objects and the plan 1046
objects, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_dfadopt as A
import m5_sparc_dfp as DF

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BASE = ['08_build/runs/m3p1044-cc/out/' + l.split()[1] for l in open(os.path.join(ROOT, A.BASE_CMD[0])) if l.startswith('EXPECT ')]
SEVEN = ['08_build/runs/m5p1046-sparc-d01/out/' + DF.out(u) for u in A.UNITS]


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual(list(A.UNITS), ['tty_conf', 'uipc_proto', 'in_proto', 'ufs_tables', 'param', 'counters', 'ioconf'])
        self.assertTrue(set(A.UNITS) < set(DF.FILES))
        self.assertEqual(sorted(set(DF.FILES) - set(A.UNITS)), ['conf', 'init_sysent', 'vers', 'vfs_conf'])
        self.assertEqual(A.OUTNAME['ioconf'], 'V1047__L2_396__ioconf.o')

    def test_lines(self):
        r, e = A.lines_now()
        self.assertEqual((len(r), len(e)), (616, 309))
        b = [l.rstrip('\n') for l in open(A.BASE_CMD[0]) if l.startswith('RUN ')]
        self.assertEqual([x.replace('V1047__', 'V1044__') for x in r[:602]], b)
        self.assertEqual(sum('V1047__' in x for x in r[:602]), 302)
        p = [l.rstrip('\n') for l in open(A.PROBE_CMD[0]) if l.startswith('RUN ')]
        for j, u in enumerate(A.UNITS):
            i = list(DF.FILES).index(u)
            self.assertEqual(r[602 + 2 * j], p[2 * i])
            self.assertEqual(r[603 + 2 * j], p[2 * i + 1].replace(DF.out(u), A.OUTNAME[u]))
        self.assertEqual(e[302:], ['EXPECT ' + A.OUTNAME[u] for u in A.UNITS])

    def test_names(self):
        r = A.names_check(BASE, SEVEN)
        self.assertTrue(r['ok'], {k: r[k] for k in r if k != 'common_shared'})
        self.assertEqual(len(r['common_shared']), 27)
        self.assertEqual(r['common_added'], ['_callout', '_cfree', '_domains', '_file'])

    def test_names_negative(self):
        self.assertFalse(A.names_check(BASE, SEVEN + SEVEN[:1])['ok'])             # a name defined twice
        self.assertFalse(A.names_check(BASE, SEVEN[:-1])['ok'])                    # ioconf missing: _pseudo_inits still asked for

    def test_refuse_existing(self):
        self.assertRaises(AssertionError, A.cmd_compare, A.REC1046[0])


if __name__ == '__main__':
    unittest.main()
