#!/usr/bin/env python3
"""test_m4_sparc_leadopt.py -- plan 992: tests of m4_sparc_leadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_leadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
L2 = ['lebuf', 'ledma']
KEY = {'lebuf': 'B', 'ledma': 'D'}
FILE = {'lebuf': 'lebuffer.c', 'ledma': 'ledma.c'}


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_l2_lines(self):
        runs, exps = A.LEM.commands(A.PROBE_NN)
        r, e = A.l2_lines(runs, exps)
        self.assertEqual((r, e), (runs[2:6], exps[1:3]))
        self.assertEqual(e, ['EXPECT P991p01__%s__%s.o' % (KEY[u], u) for u in L2])
        for j, u in enumerate(L2):
            self.assertTrue(r[2 * j].endswith(' -M src/src/bsd/dev/sparc/%s' % FILE[u]))
            self.assertTrue(r[2 * j + 1].endswith(' -o stage/P991p01__%s__%s.o' % (KEY[u], u)))
        self.assertFalse(any(x in l for l in r + e for x in ('leall', 'ledma3', 'ledebug', 'ledbg')))
        with self.assertRaises(AssertionError):                                  # leall moved to the end
            A.l2_lines(runs[2:] + runs[:2], exps[1:] + exps[:1])
        with self.assertRaises(AssertionError):                                  # only the L2 lines given
            A.l2_lines(runs[2:6], exps[1:3])
        bad = list(runs); bad[2], bad[4] = runs[4], runs[2]                      # lebuf and ledma -M lines swapped
        with self.assertRaises(AssertionError):
            A.l2_lines(bad, exps)
        bad = list(runs); bad[4], bad[6] = runs[6], runs[4]                      # ledma and ledma3 -M lines swapped (an L3 line in place)
        with self.assertRaises(AssertionError):
            A.l2_lines(bad, exps)

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (532, 267))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V989__', 'V992__') for x in be], e[:265])
        for j, u in enumerate(L2):
            k = 'S4_%03d' % (34 + j)
            self.assertEqual(r[528 + 2 * j], pr[2 * j])
            self.assertEqual(r[529 + 2 * j], pr[2 * j + 1].replace('stage/P991p01__%s__%s.o' % (KEY[u], u), 'stage/V992__%s__%s.o' % (k, u)))
            self.assertEqual(e[265 + j], 'EXPECT V992__%s__%s.o' % (k, u))
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P991p02__B__lebuf.o'] + pe[1:])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V989__S4_033__unix_signal.o', 'V989__S4_033__unix_signalX.o'), pr, pe)
        bad = list(pr); bad[3] = bad[3].replace('src/src/bsd/dev/sparc/ledma.c', 'src/src/bsd/dev/sparc/ledma3.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr[:2], pe)
        with self.assertRaises(AssertionError):                                  # a P991 name left in a base line
            A.adopt_lines(base.replace('V989__S4_033__unix_signal.o', 'P991__S4_033__unix_signal.o'), pr, pe)

    def test_overlay_pins(self):
        self.assertEqual(A.UNITS, [('lebuf', 'S4_034'), ('ledma', 'S4_035')])
        for u, k in A.UNITS:
            p = open(A.LEM.cand(A.PROBE_NN, u), 'rb').read()
            self.assertTrue(hashlib.sha256(p).hexdigest().startswith(A.OVL_SHA[u]))
            self.assertEqual(open(A.OVL[u], 'rb').read(), p)
            self.assertEqual(A.NAMES[u], [n for n, a, s in A.LEM.U[u]['funcs']])
            self.assertEqual(A.OVL[u], '07_kernel/v183.34/sparc/src/bsd/dev/sparc/' + FILE[u])
        self.assertEqual(A.PROBE_J, {'lebuf': 1, 'ledma': 2})
        self.assertEqual(sum(len(v) for v in A.NAMES.values()), 5)

    def _u(self):
        return dict(code_equal_probe=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], data=dict(ok=True), status='supported',
                    supported=True)

    def test_unit_ok(self):
        self.assertTrue(A.unit_ok(self._u()))
        for k, v in (('code_equal_probe', False), ('logs_equal_probe', False), ('stderr_empty', False), ('cmd_status', ['0', '1']),
                     ('cmd_status', None), ('data', dict(ok=False)), ('data', None), ('status', 'not supported'), ('status', 'gate'), ('supported', False)):
            u = self._u(); u[k] = v
            self.assertFalse(A.unit_ok(u), k)

    def test_ledger(self):
        names = ['n%d' % i for i in range(5)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, True), (449, {'OBJECT_MATCH': 424, 'CODE_BSS_INFERRED': 25}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (444, {'OBJECT_MATCH': 419, 'CODE_BSS_INFERRED': 25}))

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK51)
        after = list(before)
        after[45] = before[45] + ' le 조각(가) ' + ' '.join(A.NEW3) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK51[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' fb 조각(가) ' + ' '.join(A.NEW3)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' le 조각(가) ' + ' '.join(A.NEW3[:2])
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK51), 51)
        self.assertEqual(A.TOK51[-2:], ('`sparc/src/machdep/sparc/unix_signal.c`', '`--plan 989`'))
        self.assertEqual(A.NEW3, ('`sparc/src/bsd/dev/sparc/lebuffer.c`', '`sparc/src/bsd/dev/sparc/ledma.c`', '`--plan 992`'))

    def test_readme_now(self):                                                   # the written README against its plan 992 backup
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
