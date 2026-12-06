#!/usr/bin/env python3
"""test_m4_sparc_sccadopt.py -- plan 979: tests of m4_sparc_sccadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_sccadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_s1_lines(self):
        runs, exps = A.SCCM.commands(A.PROBE_NN)
        r, e = A.s1_lines(runs, exps)
        self.assertEqual((r, e), (runs[:2], exps[:1]))
        self.assertEqual(e, ['EXPECT P978p04__S1__scsi_config.o'])
        self.assertTrue(r[0].endswith(' -M src/src/bsd/dev/sparc/scsi_config.c') and r[1].endswith(' -o stage/P978p04__S1__scsi_config.o'))
        with self.assertRaises(AssertionError):
            A.s1_lines(runs[2:] + runs[:2], exps[::-1])                          # S0 first
        with self.assertRaises(AssertionError):
            A.s1_lines(runs[:2], exps[:1])                                       # only two lines given

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (516, 259))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V977__', 'V979__') for x in be], e[:258])
        self.assertEqual(r[514], pr[0])
        self.assertEqual(r[515], pr[1].replace('stage/P978p04__S1__scsi_config.o', 'stage/V979__S4_027__scsi_config.o'))
        self.assertEqual(e[258:], ['EXPECT V979__S4_027__scsi_config.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P978p03__S1__scsi_config.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V977__S4_026__scsi_transport.o', 'V977__S4_026__scsi_transportX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/bsd/dev/sparc/scsi_config.c', 'src/src/bsd/dev/sparc/scsi_config0.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr[:1], pe)
        with self.assertRaises(AssertionError):                                  # a P978 name left in a base line
            A.adopt_lines(base.replace('V977__S4_026__scsi_transport.o', 'P978__S4_026__scsi_transport.o'), pr, pe)

    def test_overlay_pins(self):
        for u, k in A.UNITS:
            p = open(A.SCCM.cand(A.PROBE_NN, u), 'rb').read()
            self.assertEqual(hashlib.sha256(p).hexdigest(), A.OVL_SHA[u])
            self.assertEqual(open(A.OVL[u], 'rb').read(), p)
        self.assertEqual(A.UNITS, [('scsi_config', 'S4_027')])
        self.assertEqual(A.NAMES['scsi_config'], [n for n, a, s in A.SCCM.U['scsi_config']['funcs'] if n != '_scsi_make_device'])
        self.assertEqual(A.UNNAMED['scsi_config'], [x for x in A.SCCM.U['scsi_config']['funcs'] if x[0] == '_scsi_make_device'])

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
        names = ['n%d' % i for i in range(4)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, True), (422, {'OBJECT_MATCH': 409, 'CODE_BSS_INFERRED': 13}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (418, {'OBJECT_MATCH': 405, 'CODE_BSS_INFERRED': 13}))

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK40)
        after = list(before)
        after[45] = before[45] + ' 같은 묶음의 앞 단위 SC 는 ' + ' '.join(A.NEW2) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK40[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 다른 문장 ' + ' '.join(A.NEW2)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 같은 묶음의 앞 단위 SC 는 ' + A.NEW2[0]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK40), 40)
        self.assertEqual(A.TOK40[-3:], ('`sparc/src/bsd/dev/sparc/scsi_control.c`', '`sparc/src/bsd/dev/sparc/scsi_transport.c`', '`--plan 977`'))

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
