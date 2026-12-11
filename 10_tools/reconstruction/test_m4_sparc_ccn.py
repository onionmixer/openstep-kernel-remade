#!/usr/bin/env python3
"""test_m4_sparc_ccn.py -- plan 1003: tests of m4_sparc_ccn.py (pure parts on the frozen p07 lines and the n01 texts; negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ccn as N
import m4_sparc_ccm as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def frozen07():
    t = open(os.path.join(ROOT, '08_build/runs/tools', X.rid('07') + '.cmd')).read().split('\n')
    return [l for l in t if l.startswith('RUN ')], [l for l in t if l.startswith('EXPECT ')]


def good(un):
    u = dict(code_equal_p07=True, logs_equal_p07=True, stderr_empty=True, cmd_status=['0', '0'], const=dict(ok=True), text_const_supported=True,
             status=N.STATUS_WANT[un])
    u.update(dict(supported=False, bss_only_unverified=True) if un == 'machine_clock' else dict(supported=True, bss_only_unverified=False))
    return u


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)

    def test_code(self):
        a = '/* x\n y */\nint\tf(void)\n{\n\n  return (0); /* c */\n}\n'
        self.assertEqual(N.code(a), ['int f(void)', '{', 'return (0);', '}'])
        self.assertNotEqual(N.code(a), N.code(a.replace('(0)', '(1)')))

    def test_sources(self):
        self.assertTrue(N.sources_ok())
        for u in N.UNITS:
            s, p = open(N.SRC[u]).read(), open(N.P07_SRC[u]).read()
            self.assertEqual(N.code(s), N.code(p))
            self.assertNotEqual(s, p)
            self.assertNotIn(X.MARK, s)
        f = open(N.SRC['fault_copy']).read()
        self.assertIn('@APPLE_LICENSE_HEADER_START@', f)
        self.assertIn('/* Modified 2026-12-11: see 07_kernel/MODIFICATIONS.md */', f)
        self.assertNotIn('APPLE_LICENSE', open(N.SRC['machine_clock']).read())

    def test_lines(self):
        r7, e7 = frozen07()
        r, e = N.lines_from(r7, e7)
        self.assertEqual(len(r), 4)
        self.assertEqual(e, ['EXPECT N1003n01__C__machine_clock.o', 'EXPECT N1003n01__F__fault_copy.o'])
        self.assertEqual([r[0], r[2]], [r7[0], r7[2]])
        for j in (1, 3):
            a, b = r7[j].split(), r[j].split()
            self.assertEqual([i for i in range(len(a)) if a[i] != b[i]], [len(a) - 1])
        self.assertEqual((r, e), N.commands())

    def test_lines_negative(self):
        r7, e7 = frozen07()
        with self.assertRaises(AssertionError):
            N.lines_from(r7[:4], e7)
        with self.assertRaises(AssertionError):
            N.lines_from(r7, e7[:2])
        sw = [r7[2], r7[3], r7[0], r7[1]] + r7[4:]
        with self.assertRaises(AssertionError):
            N.lines_from(sw, e7)
        bad = list(r7)
        bad[1] = bad[1].replace('-O2', '-O1')
        r, e = N.lines_from(bad, e7)
        self.assertNotEqual(r, N.commands()[0])

    def test_unit_ok(self):
        for un in N.UNITS:
            self.assertTrue(N.unit_ok(un, good(un)))
            for k, v in (('code_equal_p07', False), ('logs_equal_p07', False), ('stderr_empty', False), ('cmd_status', ['0', '1']),
                         ('const', dict(ok=False)), ('text_const_supported', False), ('status', 'not supported')):
                u = good(un)
                u[k] = v
                self.assertFalse(N.unit_ok(un, u), (un, k))
        u = good('machine_clock')
        u['supported'] = True
        self.assertFalse(N.unit_ok('machine_clock', u))
        u = good('fault_copy')
        u['status'] = X.STATUS_BSS
        self.assertFalse(N.unit_ok('fault_copy', u))
        self.assertFalse(N.unit_ok('clockcopy', good('fault_copy')))
        self.assertFalse(N.unit_ok('fault_copy', good('machine_clock')))

    def test_names(self):
        self.assertEqual(N.P07_J, {'machine_clock': 0, 'fault_copy': 1})
        self.assertEqual([N.out(u) for u in N.UNITS], ['N1003n01__C__machine_clock.o', 'N1003n01__F__fault_copy.o'])
        self.assertEqual([N.rel(u) for u in N.UNITS], ['src/machdep/sparc/machine_clock.c', 'src/machdep/sparc/fault_copy.c'])


if __name__ == '__main__':
    unittest.main()
