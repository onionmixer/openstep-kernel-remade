#!/usr/bin/env python3
"""test_m4_sparc_fsn.py -- plan 1005: tests of m4_sparc_fsn.py (pure parts on the frozen p04 lines and the n01 texts; negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_fsn as N
import m4_sparc_fsm as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def frozen04():
    t = open(os.path.join(ROOT, '08_build/runs/tools', X.rid('04') + '.cmd')).read().split('\n')
    return [l for l in t if l.startswith('RUN ')], [l for l in t if l.startswith('EXPECT ')]


def good():
    return dict(status='supported', supported=True, code_equal_p04=True, logs_equal_p04=True, stderr_empty=True, cmd_status=['0', '0'],
                data=dict(ok=True), commons=[])


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)

    def test_code(self):
        a = '/* x\n y */\nint\tf(void)\n{\n\n  return (0); /* c */\n}\n'
        self.assertEqual(N.code(a), ['int f(void)', '{', 'return (0);', '}'])

    def test_sources(self):
        self.assertTrue(N.sources_ok())
        for u in N.UNITS:
            s, p = open(N.SRC[u]).read(), open(N.P04_SRC[u]).read()
            self.assertEqual(N.code(s), N.code(p))
            self.assertNotIn(X.MARK, s)
            self.assertNotIn('Plan 1004 probe', s)
        self.assertEqual(open(N.SRC['fillsysinfo']).read().count('@(#)'), 1)

    def test_lines(self):
        r4, e4 = frozen04()
        R, E = N.lines_from(r4, e4)
        self.assertEqual(E, ['EXPECT N1005n01__FM__fillsysinfo.o', 'EXPECT N1005n01__P__fpu.o'])
        self.assertEqual(len(R), 4)
        self.assertEqual(R[0].split()[-2:], ['-M', 'src/src/machdep/sparc/fillsysinfo.c'])
        self.assertEqual(R[1].split()[-3:], ['src/src/machdep/sparc/fillsysinfo.c', '-o', 'stage/N1005n01__FM__fillsysinfo.o'])
        self.assertEqual(R[2], r4[2])                                     # fpu -M line unchanged
        self.assertEqual(R[3], r4[3].replace('P1004p04__P__fpu.o', 'N1005n01__P__fpu.o'))
        self.assertEqual(R[0], r4[0].replace('fsysmem.c', 'fillsysinfo.c'))
        self.assertEqual(R[1], r4[1].replace('fsysmem.c', 'fillsysinfo.c').replace('P1004p04__FM__fsysmem.o', 'N1005n01__FM__fillsysinfo.o'))
        self.assertEqual(N.commands(), (R, E))

    def test_lines_negative(self):
        r4, e4 = frozen04()
        with self.assertRaises(AssertionError):
            N.lines_from(r4[:4], e4)
        with self.assertRaises(AssertionError):
            N.lines_from(r4, e4[:2])
        bad = list(r4)
        bad[1] = bad[1].replace('-o stage/P1004p04__FM__fsysmem.o', '-o stage/x.o')
        with self.assertRaises(AssertionError):
            N.lines_from(bad, e4)

    def test_log_expected(self):
        p = b'fsysmem.o: src/src/machdep/sparc/fsysmem.c \\\n  src/x.h\n'
        self.assertEqual(N.log_expected('fillsysinfo', p), b'fillsysinfo.o: src/src/machdep/sparc/fillsysinfo.c \\\n  src/x.h\n')
        self.assertEqual(N.log_expected('fpu', p), p)
        with self.assertRaises(AssertionError):
            N.log_expected('fillsysinfo', b'x' + p)
        with self.assertRaises(AssertionError):
            N.log_expected('fillsysinfo', p + b'  src/fsysmem.h\n')
        real = open(os.path.join(ROOT, '08_build/runs', X.rid('04'), 'out/_log/00.out'), 'rb').read()
        self.assertEqual(len(N.log_expected('fillsysinfo', real)), len(real) + 8)

    def test_verdict(self):
        S = dict(global_ok=True, run_ok=True, units={u: good() for u in N.UNITS})
        self.assertTrue(all(N.unit_ok(v) for v in S['units'].values()))
        self.assertTrue(N.verdict(S))
        for k, v in [('global_ok', False), ('run_ok', False)]:
            s = copy.deepcopy(S)
            s[k] = v
            self.assertFalse(N.verdict(s), k)
        s = copy.deepcopy(S)
        del s['units']['fpu']
        self.assertFalse(N.verdict(s))
        for k, v in [('status', 'not supported'), ('supported', False), ('code_equal_p04', False), ('logs_equal_p04', False), ('stderr_empty', False),
                     ('cmd_status', ['0', '1']), ('data', dict(ok=False)), ('commons', [['_x', 4]])]:
            s = copy.deepcopy(S)
            s['units']['fillsysinfo'][k] = v
            self.assertFalse(N.unit_ok(s['units']['fillsysinfo']), k)
            self.assertFalse(N.verdict(s), k)


if __name__ == '__main__':
    unittest.main()
