#!/usr/bin/env python3
"""test_m4_sparc_zaadopt.py -- plan 974: tests of m4_sparc_zaadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_zaadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (510, 256))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V972__', 'V974__') for x in be], e[:255])
        self.assertEqual(r[508], pr[0])
        self.assertEqual(r[509], pr[1].replace('stage/P973p05__A1__zs_async.o', 'stage/V974__S4_024__zs_async.o'))
        self.assertEqual(e[255:], ['EXPECT V974__S4_024__zs_async.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P973p06__A1__zs_async.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V972__S4_023__zs_common.o', 'V972__S4_023__zs_commonX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/bsd/dev/sparc/zs_async.c', 'src/src/bsd/dev/sparc/zs_asyncX.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr + pr, pe)
        with self.assertRaises(AssertionError):                                  # a P973 name left in a base line
            A.adopt_lines(base.replace('V972__S4_023__zs_common.o', 'P973__S4_023__zs_common.o'), pr, pe)

    def test_overlay_from_probe(self):                                          # plan 974.4: exactly the four header lines
        p = open(A.PROBE_SRC[0], 'rb').read()
        o = A.overlay_from_probe(p)
        self.assertEqual(o, open(A.OVL, 'rb').read())
        self.assertEqual(o.count(b'\n'), p.count(b'\n'))
        pl, ol = p.split(b'\n'), o.split(b'\n')
        self.assertEqual([i + 1 for i in range(len(pl)) if pl[i] != ol[i]], [8, 9, 10, 11])
        with self.assertRaises(AssertionError):                                  # the probe header already changed
            A.overlay_from_probe(o)
        with self.assertRaises(AssertionError):                                  # a line added
            A.overlay_from_probe(p + b'\n')
        bad = p.replace(b'plan 973 (authored', b'plan 972 (authored', 1)
        with self.assertRaises(AssertionError):
            A.overlay_from_probe(bad)
        self.assertNotEqual(A.overlay_from_probe(p.replace(b'zsa_process(za)\n', b'zsa_process(zb)\n')), o)    # a change outside the header stays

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
        names = ['n%d' % i for i in range(21)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, True), (413, {'OBJECT_MATCH': 400, 'CODE_BSS_INFERRED': 13}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (392, {'OBJECT_MATCH': 379, 'CODE_BSS_INFERRED': 13}))

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK35)
        after = list(before)
        after[45] = before[45] + ' `zs` 비동기 구간(ZA)은 ' + ' '.join(A.NEW2) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK35[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 다른 문장 ' + ' '.join(A.NEW2)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' `zs` 비동기 구간(ZA)은 ' + A.NEW2[0]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK35), 35)

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
