#!/usr/bin/env python3
"""test_m4_sparc_cdadopt.py -- plan 996: tests of m4_sparc_cdadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_cdadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
C2 = ['ccf', 'dma']
KEY = {'ccf': 'C', 'dma': 'D'}
FILE = {'ccf': 'consconf.c', 'dma': 'dma.c'}


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_c2_lines(self):
        runs, exps = A.CDM.commands(A.PROBE_NN)
        r, e = A.c2_lines(runs, exps)
        self.assertEqual((r, e), (runs[2:6], exps[1:3]))
        self.assertEqual(e, ['EXPECT P995p03__%s__%s.o' % (KEY[u], u) for u in C2])
        for j, u in enumerate(C2):
            self.assertTrue(r[2 * j].endswith(' -M src/src/bsd/dev/sparc/%s' % FILE[u]))
            self.assertTrue(r[2 * j + 1].endswith(' -o stage/P995p03__%s__%s.o' % (KEY[u], u)))
        self.assertFalse(any(x in l for l in r + e for x in ('cdall', 'cplus', 'consdma', 'consplus')))
        with self.assertRaises(AssertionError):                                  # cdall moved to the end
            A.c2_lines(runs[2:] + runs[:2], exps[1:] + exps[:1])
        with self.assertRaises(AssertionError):                                  # only the C2 lines given
            A.c2_lines(runs[2:6], exps[1:3])
        bad = list(runs); bad[2], bad[4] = runs[4], runs[2]                      # ccf and dma -M lines swapped
        with self.assertRaises(AssertionError):
            A.c2_lines(bad, exps)
        bad = list(runs); bad[4], bad[6] = runs[6], runs[4]                      # dma and cplus -M lines swapped (a C3 line in place)
        with self.assertRaises(AssertionError):
            A.c2_lines(bad, exps)

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (538, 270))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V994__', 'V996__') for x in be], e[:268])
        for j, u in enumerate(C2):
            k = 'S4_%03d' % (37 + j)
            self.assertEqual(r[534 + 2 * j], pr[2 * j])
            self.assertEqual(r[535 + 2 * j], pr[2 * j + 1].replace('stage/P995p03__%s__%s.o' % (KEY[u], u), 'stage/V996__%s__%s.o' % (k, u)))
            self.assertEqual(e[268 + j], 'EXPECT V996__%s__%s.o' % (k, u))
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P995p02__C__ccf.o'] + pe[1:])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V994__S4_036__kdp.o', 'V994__S4_036__kdpX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/bsd/dev/sparc/consconf.c', 'src/src/bsd/dev/sparc/consdma.c')   # the ccf compile line
        self.assertNotEqual(bad[1], pr[1])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr[:2], pe)
        with self.assertRaises(AssertionError):                                  # a P995 name left in a base line
            A.adopt_lines(base.replace('V994__S4_036__kdp.o', 'P995__S4_036__kdp.o'), pr, pe)

    def test_overlay_pins(self):
        self.assertEqual(A.UNITS, [('ccf', 'S4_037'), ('dma', 'S4_038')])
        for u, k in A.UNITS:
            p = open(A.CDM.cand(A.PROBE_NN, u), 'rb').read()
            self.assertTrue(hashlib.sha256(p).hexdigest().startswith(A.OVL_SHA[u]))
            self.assertEqual(open(A.OVL[u], 'rb').read(), p)
            self.assertEqual(A.NAMES[u], [n for n, a, s in A.CDM.U[u]['funcs']])
            self.assertEqual(A.OVL[u], '07_kernel/v183.34/sparc/src/bsd/dev/sparc/' + FILE[u])
        self.assertEqual(A.PROBE_J, {'ccf': 1, 'dma': 2})
        self.assertEqual(sum(len(v) for v in A.NAMES.values()), 9)

    def _u(self):
        return dict(code_equal_probe=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], data=dict(ok=True), status='supported',
                    supported=True, commons_ok=True)

    def test_unit_ok(self):
        self.assertTrue(A.unit_ok(self._u()))
        for k, v in (('code_equal_probe', False), ('logs_equal_probe', False), ('stderr_empty', False), ('cmd_status', ['0', '1']),
                     ('cmd_status', None), ('data', dict(ok=False)), ('data', None), ('status', 'not supported'), ('status', 'gate'), ('supported', False),
                     ('commons_ok', False), ('commons_ok', None)):
            u = self._u(); u[k] = v
            self.assertFalse(A.unit_ok(u), k)
        u = self._u(); del u['commons_ok']
        self.assertFalse(A.unit_ok(u))

    def test_ledger(self):
        names = ['n%d' % i for i in range(9)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, True), (472, {'OBJECT_MATCH': 433, 'CODE_BSS_INFERRED': 39}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (463, {'OBJECT_MATCH': 424, 'CODE_BSS_INFERRED': 39}))

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK56)
        after = list(before)
        after[45] = before[45] + ' sparc-354 조각(가) ' + ' '.join(A.NEW3) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK56[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' kdp 조각(가) ' + ' '.join(A.NEW3)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' sparc-354 조각(가) ' + ' '.join(A.NEW3[:2])
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK56), 56)
        self.assertEqual(A.TOK56[-2:], ('`sparc/src/machdep/sparc/kdp_machdep.c`', '`--plan 994`'))
        self.assertEqual(A.NEW3, ('`sparc/src/bsd/dev/sparc/consconf.c`', '`sparc/src/bsd/dev/sparc/dma.c`', '`--plan 996`'))

    def test_readme_now(self):                                                   # the written README against its plan 996 backup
        self.assertTrue(A.readme_sentence_ok(open(A.README, encoding='utf-8').read().split('\n'),
                                             open(A.README_BEFORE, encoding='utf-8').read().split('\n')))

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
