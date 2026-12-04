#!/usr/bin/env python3
"""test_m4_sparc_scadopt.py -- plan 977: tests of m4_sparc_scadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_scadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (514, 258))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V974__', 'V977__') for x in be], e[:256])
        self.assertEqual((r[510], r[512]), (pr[0], pr[2]))
        self.assertEqual(r[511], pr[1].replace('stage/P976p01__C1__scsi_control.o', 'stage/V977__S4_025__scsi_control.o'))
        self.assertEqual(r[513], pr[3].replace('stage/P976p01__T1__scsi_transport.o', 'stage/V977__S4_026__scsi_transport.o'))
        self.assertEqual(e[256:], ['EXPECT V977__S4_025__scsi_control.o', 'EXPECT V977__S4_026__scsi_transport.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P976p02__C1__scsi_control.o', pe[1]])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, pe[::-1])                                     # units in the other order
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V974__S4_024__zs_async.o', 'V974__S4_024__zs_asyncX.o'), pr, pe)
        bad = list(pr); bad[3] = bad[3].replace('src/src/bsd/dev/sparc/scsi_transport.c', 'src/src/bsd/dev/sparc/scsi_transportX.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr[:2], pe)
        with self.assertRaises(AssertionError):                                  # a P976 name left in a base line
            A.adopt_lines(base.replace('V974__S4_024__zs_async.o', 'P976__S4_024__zs_async.o'), pr, pe)

    def test_overlay_pins(self):
        for u, k in A.UNITS:
            p = open(A.SCM.cand(A.PROBE_NN, u), 'rb').read()
            self.assertEqual(hashlib.sha256(p).hexdigest(), A.OVL_SHA[u])
            self.assertEqual(open(A.OVL[u], 'rb').read(), p)
        self.assertEqual([n for u, k in A.UNITS for n in A.NAMES[u]], ['_scsi_ifgetcap', '_scsi_ifsetcap', '_scsi_abort', '_scsi_reset', '_pkt_transport'])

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
        names = ['n%d' % i for i in range(5)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, True), (418, {'OBJECT_MATCH': 405, 'CODE_BSS_INFERRED': 13}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (413, {'OBJECT_MATCH': 400, 'CODE_BSS_INFERRED': 13}))

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK37)
        after = list(before)
        after[45] = before[45] + ' `scsi_control.c` 묶음의 작은 두 단위는 ' + ' '.join(A.NEW3) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK37[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 다른 문장 ' + ' '.join(A.NEW3)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' `scsi_control.c` 묶음의 작은 두 단위는 ' + ' '.join(A.NEW3[:2])
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK37), 37)
        self.assertEqual(A.TOK37[-2:], ('`sparc/src/bsd/dev/sparc/zs_async.c`', '`--plan 974`'))

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
