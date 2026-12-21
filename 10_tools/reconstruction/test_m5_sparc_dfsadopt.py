#!/usr/bin/env python3
"""test_m5_sparc_dfsadopt.py -- plan 1049: tests of m5_sparc_dfsadopt.py (the derived lines, the name check on the m3p1047-cc objects and the plan 1048
objects, the document check, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_dfsadopt as A
import m5_sparc_dfsp as SP
import m5_sparc_dfp as DF

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BASE = ['08_build/runs/m3p1047-cc/out/' + l.split()[1] for l in open(os.path.join(ROOT, A.BASE_CMD[0])) if l.startswith('EXPECT ')]
FOUR = ['08_build/runs/m5p1048-sparc-p01/out/' + SP.out('01', u) for u in A.UNITS]


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual(list(A.UNITS), ['vers', 'init_sysent', 'vfs_conf', 'conf'])
        self.assertEqual(sorted(set(DF.FILES) - set(A.UNITS)), ['counters', 'in_proto', 'ioconf', 'param', 'tty_conf', 'ufs_tables', 'uipc_proto'])
        self.assertEqual(A.OUTNAME['conf'], 'V1049__L2_395__conf.o')
        self.assertEqual(A.OVL['conf'], '07_kernel/v183.34/sparc/src/bsd/dev/sparc/conf.c')
        for u in A.UNITS:
            self.assertEqual(open(A.OVL[u], 'rb').read(), open(SP.tdir('01') + SP.UNITS[u], 'rb').read())

    def test_lines(self):
        r, e = A.lines_now()
        self.assertEqual((len(r), len(e)), (624, 313))
        b = [l.rstrip('\n') for l in open(A.BASE_CMD[0]) if l.startswith('RUN ')]
        self.assertEqual([x.replace('V1049__', 'V1047__') for x in r[:616]], b)
        self.assertEqual(sum('V1049__' in x for x in r[:616]), 309)
        p = [l.rstrip('\n') for l in open(A.PROBE_CMD[0]) if l.startswith('RUN ')]
        for j, u in enumerate(A.UNITS):
            self.assertEqual(r[616 + 2 * j], p[2 * j])
            self.assertEqual(r[617 + 2 * j], p[2 * j + 1].replace(SP.out('01', u), A.OUTNAME[u]))
        self.assertEqual(e[309:], ['EXPECT ' + A.OUTNAME[u] for u in A.UNITS])

    def test_names(self):
        r = A.names_check(BASE, FOUR)
        self.assertTrue(r['ok'], {k: r[k] for k in r if k != 'common_shared'})
        self.assertEqual(len(r['common_shared']), 13)

    def test_names_negative(self):
        self.assertFalse(A.names_check(BASE, FOUR + FOUR[:1])['ok'])             # a name defined twice
        self.assertFalse(A.names_check(BASE, FOUR[:-1])['ok'])                   # conf missing

    def test_documents(self):
        r = A.documents_ok()
        self.assertTrue(r['ok'], r)
        self.assertEqual(r['provenance_rows'], 4)

    def test_refuse_existing(self):
        self.assertRaises(AssertionError, A.cmd_compare, A.REC1048[0])


if __name__ == '__main__':
    unittest.main()
