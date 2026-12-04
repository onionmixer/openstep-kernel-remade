#!/usr/bin/env python3
"""test_m4_sparc_zcadopt.py -- plan 972: tests of m4_sparc_zcadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_zcadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (508, 255))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V968__', 'V972__') for x in be], e[:254])
        self.assertEqual(r[506], pr[0])
        self.assertEqual(r[507], pr[1].replace('stage/P971__Z1__zs_common.o', 'stage/V972__S4_023__zs_common.o'))
        self.assertEqual(e[254:], ['EXPECT V972__S4_023__zs_common.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P971__Z2__zs_common.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V968__S4_022__espdma.o', 'V968__S4_022__espdmaX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/bsd/dev/sparc/zs_common.c', 'src/src/bsd/dev/sparc/zs_commonX.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr + pr, pe)
        with self.assertRaises(AssertionError):                                  # a P971 name left in a base line
            A.adopt_lines(base.replace('V968__S4_022__espdma.o', 'P971__S4_022__espdma.o'), pr, pe)

    def test_overlay_from_probe(self):                                          # plan 972.4: exactly the four header lines
        p = open(A.PROBE_SRC[0], 'rb').read()
        o = A.overlay_from_probe(p)
        self.assertEqual(o, open(A.OVL, 'rb').read())
        self.assertEqual(o.count(b'\n'), p.count(b'\n'))
        pl, ol = p.split(b'\n'), o.split(b'\n')
        self.assertEqual([i + 1 for i in range(len(pl)) if pl[i] != ol[i]], [6, 7, 8, 9])
        with self.assertRaises(AssertionError):                                  # the probe header already changed
            A.overlay_from_probe(o)
        with self.assertRaises(AssertionError):                                  # a line added
            A.overlay_from_probe(p + b'\n')
        bad = p.replace(b'plan 969 (authored', b'plan 968 (authored', 1)
        with self.assertRaises(AssertionError):
            A.overlay_from_probe(bad)
        self.assertNotEqual(A.overlay_from_probe(p.replace(b'\tregister short v;', b'\tshort v;')), o)    # a change outside the header stays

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
        names = ['n%d' % i for i in range(9)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, True), (392, {'OBJECT_MATCH': 379, 'CODE_BSS_INFERRED': 13}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (383, {'OBJECT_MATCH': 370, 'CODE_BSS_INFERRED': 13}))

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK33)
        after = list(before)
        after[45] = before[45] + ' `zs` 공통 구간(ZC)은 ' + ' '.join(A.NEW2) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK33[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 다른 문장 ' + ' '.join(A.NEW2)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' `zs` 공통 구간(ZC)은 ' + A.NEW2[0]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK33), 33)

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
