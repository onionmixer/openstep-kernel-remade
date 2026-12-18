#!/usr/bin/env python3
"""test_m4_sparc_pcadopt.py -- plan 1009: tests of m4_sparc_pcadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_pcadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_probe_lines(self):
        r, e = A.probe_lines()
        self.assertEqual((len(r), len(e)), (2, 1))
        self.assertEqual(e, ['EXPECT N1009n01__B__pcb.o'])
        self.assertTrue(r[0].endswith(' -M src/src/machdep/sparc/pcb.c'))
        self.assertTrue(r[1].endswith(' -c src/src/machdep/sparc/pcb.c -o stage/N1009n01__B__pcb.o'))

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (556, 279))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V1005__', 'V1009__') for x in be], e[:278])
        self.assertEqual(r[554], pr[0])
        self.assertEqual(r[555], pr[1].replace('stage/N1009n01__B__pcb.o', 'stage/V1009__S4_047__pcb.o'))
        self.assertEqual(e[278], 'EXPECT V1009__S4_047__pcb.o')
        with self.assertRaises(AssertionError):                                  # an output name of another iteration
            A.adopt_lines(base, pr, ['EXPECT N1009n02__B__pcb.o'])
        with self.assertRaises(AssertionError):                                  # the base run's last object changed
            A.adopt_lines(base.replace('V1005__S4_046__fpu.o', 'V1005__S4_046__fpuX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/machdep/sparc/pcb.c', 'src/src/machdep/sparc/pcbx.c')
        self.assertNotEqual(bad[1], pr[1])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):                                  # the -M line only
            A.adopt_lines(base, pr[:1], pe)
        with self.assertRaises(AssertionError):                                  # the lines swapped
            A.adopt_lines(base, pr[::-1], pe)
        with self.assertRaises(AssertionError):                                  # a probe name left in a base line
            A.adopt_lines(base.replace('V1005__S4_046__fpu.o', 'N1009__S4_046__fpu.o'), pr, pe)
        with self.assertRaises(AssertionError):                                  # the m3p1003-cc lines as base
            A.adopt_lines(open('08_build/runs/tools/m3p1003-cc.cmd').read(), pr, pe)

    def test_overlay_pins(self):
        self.assertEqual((A.UNIT, A.UKEY, A.KEY, A.OUTNAME), ('pcb', 'S4_047', 'B', 'V1009__S4_047__pcb.o'))
        p = open(A.N.SRC, 'rb').read()
        self.assertTrue(hashlib.sha256(p).hexdigest().startswith(A.OVL_SHA))
        self.assertEqual(open(A.OVL, 'rb').read(), p)
        self.assertEqual(A.OVL, '07_kernel/v183.34/sparc/src/machdep/sparc/pcb.c')
        s = A.X.spec('pcb')
        self.assertEqual((len(s['funcs']), s['local_text']), (24, []))
        r = json.load(open(A.RECN01[0]))
        self.assertTrue(r['summary']['unit']['object'][1].startswith(A.PROBE_OBJ))
        self.assertEqual(A.COMMONS_WANT, [['_pcb_zone', 8]])

    def test_bss_sets(self):
        b = ['o%d.o' % i for i in range(36)]
        self.assertTrue(A.bss_sets_ok(b, list(reversed(b)), []))
        self.assertFalse(A.bss_sets_ok(b, b[:-1], []))
        self.assertFalse(A.bss_sets_ok(b, b[:-1] + ['x.o'], []))
        self.assertFalse(A.bss_sets_ok(b, b, ['S4_047__pcb.o']))
        self.assertFalse(A.bss_sets_ok(b[:35], b[:35], []))
        self.assertFalse(A.bss_sets_ok(b[:35] + b[:1], b[:35] + b[:1], []))     # a duplicate

    def _u(self):
        return dict(status='supported', supported=True, code_equal_probe=True, code_equal_p06=True, logs_equal_probe=True, stderr_empty=True,
                    cmd_status=['0', '0'], data=dict(ok=True), commons=[['_pcb_zone', 8]], commons_external=True)

    def test_unit_ok(self):
        self.assertTrue(A.unit_ok(self._u()))
        for k, v in (('code_equal_probe', False), ('code_equal_p06', False), ('logs_equal_probe', False), ('stderr_empty', False),
                     ('cmd_status', ['0', '1']), ('cmd_status', None), ('data', dict(ok=False)), ('data', None), ('commons', []),
                     ('commons', [['_pcb_zone', 4]]), ('commons', [['_pcb_zone', 8], ['_x', 4]]), ('commons', None),
                     ('commons_external', False), ('commons_external', None), ('status', 'not supported'), ('status', 'gate'), ('supported', False)):
            u = self._u(); u[k] = v
            self.assertFalse(A.unit_ok(u), k)

    def test_ledger(self):
        om = ['o%d' % i for i in range(24)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, om, True), (552, {'OBJECT_MATCH': 491, 'CODE_BSS_INFERRED': 61}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, om, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (528, {'OBJECT_MATCH': 467, 'CODE_BSS_INFERRED': 61}))
        r = json.load(open(A.REC1005[0]))
        self.assertEqual((r['summary']['m4_ledger']['accepted'], r['summary']['m4_ledger']['by_grade']), A.LEDGER_BEFORE)

    def test_decision_provenance(self):
        dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
        self.assertTrue(A.decision_ok(dl))
        for d in ('D345', 'D346', 'D347'):
            self.assertFalse(A.decision_ok([l for l in dl if not l.startswith('| %s |' % d)]), d)
            self.assertFalse(A.decision_ok(dl + [l for l in dl if l.startswith('| %s |' % d)]), d)
        self.assertFalse(A.decision_ok([l.replace('"다음작업을 신중하게 진행합니다."', '"진행합니다."') for l in dl]))
        prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
        h = hashlib.sha256(open(A.OVL, 'rb').read()).hexdigest()
        self.assertTrue(A.provenance_ok(prov, A.OVL, h))
        self.assertFalse(A.provenance_ok(prov, A.OVL, '0' * 64))
        self.assertFalse(A.provenance_ok(prov + [r for r in prov if r[0] == A.OVL], A.OVL, h))
        bad = [r[:6] + [r[6] + '; x'] if r[0] == A.OVL else r for r in prov]
        self.assertFalse(A.provenance_ok(bad, A.OVL, h))
        bad = [r[:1] + ['darwin01+authored'] + r[2:] if r[0] == A.OVL else r for r in prov]
        self.assertFalse(A.provenance_ok(bad, A.OVL, h))
        bad = [r[:5] + [r[5].replace('plan 1009 (D345, D346, D347)', 'plan 1009 (D347)')] + r[6:] if r[0] == A.OVL else r for r in prov]
        self.assertFalse(A.provenance_ok(bad, A.OVL, h))

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK70)
        after = list(before)
        after[45] = before[45] + ' pcb 조각(가) ' + ' '.join(A.NEW2) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK70[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' fillsysinfo 조각(가) ' + ' '.join(A.NEW2)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' pcb 조각(가) ' + A.NEW2[0]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK70), 70)
        self.assertEqual(A.TOK70[-1], '`--plan 1005`')
        self.assertEqual(A.NEW2, ('`sparc/src/machdep/sparc/pcb.c`', '`--plan 1009`'))

    def test_readme_now(self):                                                   # the written README against its plan 1009 backup
        self.assertTrue(A.readme_sentence_ok(open(A.README, encoding='utf-8').read().split('\n'),
                                             open(A.README_BEFORE, encoding='utf-8').read().split('\n')))

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        self.assertEqual(len(A.ACCEPT_KEYS), 11)
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
