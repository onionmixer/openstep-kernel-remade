#!/usr/bin/env python3
"""test_m4_sparc_icadopt.py -- plan 966: tests of m4_sparc_icadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_icadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (504, 253))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V964__', 'V966__') for x in be], e[:252])
        self.assertEqual(r[502], pr[0])
        self.assertEqual(r[503], pr[1].replace('stage/P965p09__I1__intr_iom.o', 'stage/V966__S4_021__intr_iom.o'))
        self.assertEqual(e[252:], ['EXPECT V966__S4_021__intr_iom.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P965p08__I1__intr_iom.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V964__S4_020__machdep.o', 'V964__S4_020__machdepX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/machdep/sparc/intr_iom.c', 'src/src/machdep/sparc/intr_iomX.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr + pr, pe)

    def _u(self):
        return dict(code_equal_probe=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], data=dict(ok=True), status='supported',
                    supported=True)

    def test_unit_ok(self):
        self.assertTrue(A.unit_ok(self._u()))
        for k, v in (('code_equal_probe', False), ('logs_equal_probe', False), ('stderr_empty', False), ('cmd_status', ['0', '1']),
                     ('cmd_status', None), ('data', dict(ok=False)), ('data', None), ('status', 'not supported'), ('supported', False)):
            u = self._u(); u[k] = v
            self.assertFalse(A.unit_ok(u), k)

    def test_ledger(self):
        names = ['n%d' % i for i in range(14)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, True), (380, {'OBJECT_MATCH': 367, 'CODE_BSS_INFERRED': 13}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (366, {'OBJECT_MATCH': 353, 'CODE_BSS_INFERRED': 13}))
        self.assertEqual(A.LEDGER_BEFORE[1], {'OBJECT_MATCH': 353, 'CODE_BSS_INFERRED': 13})    # the input is not changed

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK29)
        after = list(before)
        after[45] = before[45] + ' `intr_iom` 구간은 ' + ' '.join(A.NEW2) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK29[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 다른 문장 ' + ' '.join(A.NEW2)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' `intr_iom` 구간은 ' + A.NEW2[0]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK29), 29)

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        self.assertNotIn('bss_set_ok', A.ACCEPT_KEYS)
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
