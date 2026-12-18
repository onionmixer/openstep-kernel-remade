#!/usr/bin/env python3
"""test_m4_sparc_pcn.py -- plan 1009: tests of m4_sparc_pcn.py (pure parts on the frozen p06 lines and the n01 text; negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_pcn as N
import m4_sparc_pcbm as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def frozen06():
    t = open(os.path.join(ROOT, '08_build/runs/tools', X.rid('06') + '.cmd')).read().split('\n')
    return [l for l in t if l.startswith('RUN ')], [l for l in t if l.startswith('EXPECT ')]


def good():
    return dict(status='supported', supported=True, code_equal_p06=True, logs_equal_p06=True, stderr_empty=True, cmd_status=['0', '0'],
                data=dict(ok=True), commons=[['_pcb_zone', 8]], commons_external=True)


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)

    def test_code(self):
        a = '/* x\n y */\nint\tf(void)\n{\n\n  return (0); /* c */\n}\n'
        self.assertEqual(N.code(a), ['int f(void)', '{', 'return (0);', '}'])

    def test_source(self):
        self.assertTrue(N.sources_ok())
        s, p = open(N.SRC).read(), open(N.P06_SRC).read()
        self.assertEqual(N.code(s), N.code(p))
        self.assertNotIn(X.MARK, s)
        self.assertNotIn('Plan 1007 probe', s)
        self.assertEqual([l for l in s.split('\n') if 'volatile' in l and not l.startswith(' *')], [l for l in p.split('\n') if 'volatile' in l])

    def test_lines(self):
        r6, e6 = frozen06()
        R, E = N.lines_from(r6, e6)
        self.assertEqual(E, ['EXPECT N1009n01__B__pcb.o'])
        self.assertEqual(R[0], r6[0])                                     # -M line unchanged
        self.assertEqual(R[1], r6[1].replace('stage/P1007p06__B__pcb.o', 'stage/N1009n01__B__pcb.o'))
        self.assertEqual(R[1].split()[-3:], ['src/src/machdep/sparc/pcb.c', '-o', 'stage/N1009n01__B__pcb.o'])
        self.assertEqual(N.commands(), (R, E))

    def test_lines_negative(self):
        r6, e6 = frozen06()
        with self.assertRaises(AssertionError):
            N.lines_from(r6[:1], e6)
        with self.assertRaises(AssertionError):
            N.lines_from(r6, ['EXPECT x.o'])
        bad = list(r6)
        bad[1] = bad[1].replace('-o stage/P1007p06__B__pcb.o', '-o stage/x.o')
        with self.assertRaises(AssertionError):
            N.lines_from(bad, e6)
        bad = list(r6)
        bad[0] = bad[0].replace('src/src/machdep/sparc/pcb.c', 'src/src/machdep/sparc/pcbx.c')
        with self.assertRaises(AssertionError):
            N.lines_from(bad, e6)
        bad = list(r6)
        bad[1] = bad[1].replace(' -c src/src/machdep/sparc/pcb.c', ' -c src/src/machdep/sparc/other.c')
        with self.assertRaises(AssertionError):
            N.lines_from(bad, e6)

    def test_unit_ok(self):
        self.assertTrue(N.unit_ok(good()))
        for k, v in [('status', 'not supported'), ('supported', False), ('code_equal_p06', False), ('logs_equal_p06', False),
                     ('stderr_empty', False), ('cmd_status', ['0', '1']), ('data', dict(ok=False)), ('commons', []),
                     ('commons', [['_pcb_zone', 4]]), ('commons', [['_pcb_zone', 8], ['_x', 4]]), ('commons_external', False)]:
            u = good()
            u[k] = v
            self.assertFalse(N.unit_ok(u), k)

    def test_verdict(self):
        S = dict(global_ok=True, run_ok=True, unit=good())
        self.assertTrue(N.verdict(S))
        for k in ('global_ok', 'run_ok'):
            S2 = dict(S)
            S2[k] = False
            self.assertFalse(N.verdict(S2), k)
        self.assertFalse(N.verdict(dict(global_ok=True, run_ok=True)))


if __name__ == '__main__':
    unittest.main()
