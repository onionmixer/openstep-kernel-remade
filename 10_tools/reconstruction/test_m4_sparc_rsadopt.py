#!/usr/bin/env python3
"""test_m4_sparc_rsadopt.py -- plan 981: tests of m4_sparc_rsadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib, copy, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_rsadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_r1_lines(self):
        runs, exps = A.RDM.commands(A.PROBE_NN)
        r, e = A.r1_lines(runs, exps)
        self.assertEqual((r, e), (runs[:2], exps[:1]))
        self.assertEqual(e, ['EXPECT P980p03__R1__scsi_resource.o'])
        self.assertTrue(r[0].endswith(' -M src/src/bsd/dev/sparc/scsi_resource.c') and r[1].endswith(' -o stage/P980p03__R1__scsi_resource.o'))
        with self.assertRaises(AssertionError):
            A.r1_lines(runs[2:] + runs[:2], exps[::-1])                          # R0 first
        with self.assertRaises(AssertionError):
            A.r1_lines(runs[:2], exps[:1])                                       # only two lines given

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (518, 260))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V979__', 'V981__') for x in be], e[:259])
        self.assertEqual(r[516], pr[0])
        self.assertEqual(r[517], pr[1].replace('stage/P980p03__R1__scsi_resource.o', 'stage/V981__S4_028__scsi_resource.o'))
        self.assertEqual(e[259:], ['EXPECT V981__S4_028__scsi_resource.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P980p02__R1__scsi_resource.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V979__S4_027__scsi_config.o', 'V979__S4_027__scsi_configX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/bsd/dev/sparc/scsi_resource.c', 'src/src/bsd/dev/sparc/scsi_resource0.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr[:1], pe)
        with self.assertRaises(AssertionError):                                  # a P980 name left in a base line
            A.adopt_lines(base.replace('V979__S4_027__scsi_config.o', 'P980__S4_027__scsi_config.o'), pr, pe)

    def test_overlay_pins(self):
        for u, k in A.UNITS:
            p = open(A.RDM.cand(A.PROBE_NN, u), 'rb').read()
            self.assertTrue(hashlib.sha256(p).hexdigest().startswith(A.OVL_SHA[u]))
            self.assertEqual(open(A.OVL[u], 'rb').read(), p)
        self.assertEqual(A.UNITS, [('scsi_resource', 'S4_028')])
        self.assertEqual(A.NAMES['scsi_resource'], [n for n, a, s in A.RDM.U['scsi_resource']['funcs'] if n not in A.RDM.LOCAL_TEXT])
        self.assertEqual(A.UNNAMED['scsi_resource'], [x for x in A.RDM.U['scsi_resource']['funcs'] if x[0] in A.RDM.LOCAL_TEXT])
        self.assertEqual(A.BSS_WANT, [A.RDM.BSS[0], A.RDM.BSS[0] + A.RDM.BSS[1]])

    def _z(self):
        return dict(problems=[], checks={'a': True, 'b': True}, candidate=list(A.BSS_WANT), negative_check=dict(detected=True))

    def test_bss_classify(self):
        self.assertEqual(A.bss_classify(self._z(), [], 'reference-inferred'), (True, 'CODE+BSS_INFERRED'))
        self.assertEqual(A.bss_classify(self._z(), [], 'reference-inferred-single'), (False, None))
        self.assertEqual(A.bss_classify(self._z(), ['x.o'], 'reference-inferred'), (False, None))
        self.assertEqual(A.bss_classify(self._z(), None, 'reference-inferred'), (False, None))
        z = self._z(); z['checks']['b'] = False
        self.assertEqual(A.bss_classify(z, [], 'reference-inferred'), (False, None))
        z = self._z(); z['checks'] = {}
        self.assertEqual(A.bss_classify(z, [], 'reference-inferred'), (False, None))
        z = self._z(); z['candidate'] = [0xf0131498, 0xf013149c]
        self.assertEqual(A.bss_classify(z, [], 'reference-inferred'), (False, None))
        z = self._z(); z['problems'] = ['p']
        self.assertEqual(A.bss_classify(z, [], 'reference-inferred'), (False, None))
        z = self._z(); z['negative_check']['detected'] = False
        self.assertEqual(A.bss_classify(z, [], 'reference-inferred'), (False, None))

    def _u(self):
        return dict(code_equal_probe=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], data=dict(ok=True), status=A.STATUS_WANT,
                    supported=False, bss_only_unverified=True, text_data_supported=True, bss=dict(classification='CODE+BSS_INFERRED'))

    def test_unit_ok(self):
        self.assertTrue(A.unit_ok(self._u()))
        for k, v in (('code_equal_probe', False), ('logs_equal_probe', False), ('stderr_empty', False), ('cmd_status', ['0', '1']),
                     ('cmd_status', None), ('data', dict(ok=False)), ('data', None), ('status', 'not supported'), ('status', 'supported'),
                     ('supported', True), ('bss_only_unverified', False), ('text_data_supported', False), ('bss', dict(classification=None)),
                     ('bss', None)):
            u = self._u(); u[k] = v
            self.assertFalse(A.unit_ok(u), k)
        u = self._u(); del u['bss']
        self.assertFalse(A.unit_ok(u))
        self.assertFalse(A.unit_ok(dict(self._u(), status='supported', supported=True, bss_only_unverified=False)))   # must be the bss form

    def test_ledger(self):
        names = ['n%d' % i for i in range(12)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, True), (434, {'OBJECT_MATCH': 409, 'CODE_BSS_INFERRED': 25}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (422, {'OBJECT_MATCH': 409, 'CODE_BSS_INFERRED': 13}))

    def test_others(self):
        r923 = json.load(open(A.REC923[0])); r964 = json.load(open(A.REC964[0]))
        o = A.others31(r923, r964)
        self.assertEqual(len(o), 31)
        self.assertEqual(o[-1], (0xf0131498, 0xf013149c, 'V964__S4_020__machdep.o'))
        self.assertIn(A.KSA.NSTIMER_OBJ, [x[2] for x in o])
        self.assertEqual(A.KSA.neighbours(A.BSS_WANT, o), dict(below=['0xf0131498', '0xf013149c', 'V964__S4_020__machdep.o'],
                                                               above=['0xf0133050', '0xf01330a0', 'V815__L2_358__generalFuncs.o']))
        bad = copy.deepcopy(r923); bad['bss_others'] = bad['bss_others'][:-1]
        with self.assertRaises(AssertionError):
            A.others31(bad, r964)

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK42)
        after = list(before)
        after[45] = before[45] + ' 같은 묶음의 단위 R 은 ' + ' '.join(A.NEW2) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK42[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 다른 문장 ' + ' '.join(A.NEW2)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 같은 묶음의 단위 R 은 ' + A.NEW2[0]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK42), 42)
        self.assertEqual(A.TOK42[-2:], ('`sparc/src/bsd/dev/sparc/scsi_config.c`', '`--plan 979`'))

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        self.assertIn('bss_set_ok', A.ACCEPT_KEYS)
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
