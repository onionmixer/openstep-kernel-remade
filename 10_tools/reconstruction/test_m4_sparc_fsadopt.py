#!/usr/bin/env python3
"""test_m4_sparc_fsadopt.py -- plan 1005: tests of m4_sparc_fsadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_fsadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
FP = ['fillsysinfo', 'fpu']
KEY = {'fillsysinfo': 'FM', 'fpu': 'P'}


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_probe_lines(self):
        r, e = A.probe_lines()
        self.assertEqual((len(r), len(e)), (4, 2))
        self.assertEqual(e, ['EXPECT N1005n01__%s__%s.o' % (KEY[u], u) for u in FP])
        for j, u in enumerate(FP):
            self.assertTrue(r[2 * j].endswith(' -M src/src/machdep/sparc/%s.c' % u))
            self.assertTrue(r[2 * j + 1].endswith(' -c src/src/machdep/sparc/%s.c -o stage/N1005n01__%s__%s.o' % (u, KEY[u], u)))
        self.assertFalse(any('fsysmem' in l for l in r + e))

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (554, 278))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V1003__', 'V1005__') for x in be], e[:276])
        for j, u in enumerate(FP):
            k = 'S4_%03d' % (45 + j)
            self.assertEqual(r[550 + 2 * j], pr[2 * j])
            self.assertEqual(r[551 + 2 * j], pr[2 * j + 1].replace('stage/N1005n01__%s__%s.o' % (KEY[u], u), 'stage/V1005__%s__%s.o' % (k, u)))
            self.assertEqual(e[276 + j], 'EXPECT V1005__%s__%s.o' % (k, u))
        with self.assertRaises(AssertionError):                                  # an output name of another iteration
            A.adopt_lines(base, pr, ['EXPECT N1005n02__FM__fillsysinfo.o'] + pe[1:])
        with self.assertRaises(AssertionError):                                  # the base run's last object changed
            A.adopt_lines(base.replace('V1003__S4_044__fault_copy.o', 'V1003__S4_044__fault_copyX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/machdep/sparc/fillsysinfo.c', 'src/src/machdep/sparc/fsysmem.c')   # the probe path
        self.assertNotEqual(bad[1], pr[1])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):                                  # one unit only
            A.adopt_lines(base, pr[:2], pe)
        with self.assertRaises(AssertionError):                                  # the units swapped
            A.adopt_lines(base, pr[2:] + pr[:2], pe[1:] + pe[:1])
        with self.assertRaises(AssertionError):                                  # a probe name left in a base line
            A.adopt_lines(base.replace('V1003__S4_044__fault_copy.o', 'N1005__S4_044__fault_copy.o'), pr, pe)
        with self.assertRaises(AssertionError):                                  # the m3p1000-cc lines as base
            A.adopt_lines(open('08_build/runs/tools/m3p1000-cc.cmd').read(), pr, pe)

    def test_overlay_pins(self):
        self.assertEqual(A.UNITS, [('fillsysinfo', 'S4_045'), ('fpu', 'S4_046')])
        self.assertEqual(A.KEY, {'fillsysinfo': 'fsysmem', 'fpu': 'fpu'})
        for u, k in A.UNITS:
            p = open(A.N.SRC[u], 'rb').read()
            self.assertTrue(hashlib.sha256(p).hexdigest().startswith(A.OVL_SHA[u]))
            self.assertEqual(open(A.OVL[u], 'rb').read(), p)
            self.assertEqual(A.OVL[u], '07_kernel/v183.34/sparc/src/machdep/sparc/%s.c' % u)
        self.assertEqual(A.PROBE_J, {'fillsysinfo': 0, 'fpu': 1})
        names = {u: [n for n, a, s in A.X.spec(A.KEY[u])['funcs'] if n not in A.X.spec(A.KEY[u])['local_text']] for u in FP}
        self.assertEqual([len(names[u]) for u in FP], [8, 6])
        self.assertEqual([(n, hex(a)) for n, a, s in A.X.spec('fsysmem')['funcs'] if n in A.X.spec('fsysmem')['local_text']],
                         [('_map_tree', '0xf00981d0'), ('_map_dev', '0xf0098348')])
        self.assertEqual(A.X.spec('fpu')['local_text'], [])
        r = json.load(open(A.RECN01[0]))
        for u in FP:
            self.assertTrue(r['summary']['units'][u]['object'][1].startswith(A.PROBE_OBJ[u]))

    def test_bss_sets(self):
        b = ['o%d.o' % i for i in range(36)]
        self.assertTrue(A.bss_sets_ok(b, list(reversed(b)), []))
        self.assertFalse(A.bss_sets_ok(b, b[:-1], []))
        self.assertFalse(A.bss_sets_ok(b, b[:-1] + ['x.o'], []))
        self.assertFalse(A.bss_sets_ok(b, b, ['S4_045__fillsysinfo.o']))
        self.assertFalse(A.bss_sets_ok(b[:35], b[:35], []))                     # the plan 1003 count 35 is not the base now
        self.assertFalse(A.bss_sets_ok(b[:35] + b[:1], b[:35] + b[:1], []))     # a duplicate

    def _u(self):
        return dict(status='supported', supported=True, code_equal_probe=True, code_equal_p04=True, logs_equal_probe=True, stderr_empty=True,
                    cmd_status=['0', '0'], data=dict(ok=True), commons=[])

    def test_unit_ok(self):
        for un in FP:
            self.assertTrue(A.unit_ok(un, self._u()), un)
            for k, v in (('code_equal_probe', False), ('code_equal_p04', False), ('logs_equal_probe', False), ('stderr_empty', False),
                         ('cmd_status', ['0', '1']), ('cmd_status', None), ('data', dict(ok=False)), ('data', None), ('commons', [['_x', 4]]),
                         ('commons', None), ('status', 'not supported'), ('status', 'gate'), ('supported', False)):
                u = self._u(); u[k] = v
                self.assertFalse(A.unit_ok(un, u), (un, k))
        self.assertFalse(A.unit_ok('fsysmem', self._u()))
        self.assertFalse(A.unit_ok('fsysmemfpu', self._u()))

    def test_ledger(self):
        om = ['o%d' % i for i in range(14)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, om, True), (528, {'OBJECT_MATCH': 467, 'CODE_BSS_INFERRED': 61}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, om, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (514, {'OBJECT_MATCH': 453, 'CODE_BSS_INFERRED': 61}))
        r = json.load(open(A.REC1003[0]))
        self.assertEqual((r['summary']['m4_ledger']['accepted'], r['summary']['m4_ledger']['by_grade']), A.LEDGER_BEFORE)

    def test_decision_provenance(self):
        dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
        self.assertTrue(A.decision_ok(dl))
        self.assertFalse(A.decision_ok([l for l in dl if not l.startswith('| D343 |')]))
        self.assertFalse(A.decision_ok([l.replace('권장안으로 진행하세요', '한 파일로 진행하세요') for l in dl]))
        self.assertFalse(A.decision_ok(dl + [l for l in dl if l.startswith('| D342 |')]))
        prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
        for u, k in A.UNITS:
            h = hashlib.sha256(open(A.OVL[u], 'rb').read()).hexdigest()
            self.assertTrue(A.provenance_ok(prov, A.OVL[u], h), u)
            self.assertFalse(A.provenance_ok(prov, A.OVL[u], '0' * 64), u)
            self.assertFalse(A.provenance_ok(prov + [r for r in prov if r[0] == A.OVL[u]], A.OVL[u], h), u)
            bad = [r[:6] + [r[6] + '; x'] if r[0] == A.OVL[u] else r for r in prov]
            self.assertFalse(A.provenance_ok(bad, A.OVL[u], h), u)
            bad = [r[:1] + ['darwin01+authored'] + r[2:] if r[0] == A.OVL[u] else r for r in prov]
            self.assertFalse(A.provenance_ok(bad, A.OVL[u], h), u)

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK67)
        after = list(before)
        after[45] = before[45] + ' fillsysinfo·memerr·fpu 조각(가) ' + ' '.join(A.NEW3) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK67[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 시계·복사 조각(가) ' + ' '.join(A.NEW3)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' fillsysinfo·memerr·fpu 조각(가) ' + ' '.join(A.NEW3[:2])
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK67), 67)
        self.assertEqual(A.TOK67[-1], '`--plan 1003`')
        self.assertEqual(A.NEW3, ('`sparc/src/machdep/sparc/fillsysinfo.c`', '`sparc/src/machdep/sparc/fpu.c`', '`--plan 1005`'))

    def test_readme_now(self):                                                   # the written README against its plan 1005 backup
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
