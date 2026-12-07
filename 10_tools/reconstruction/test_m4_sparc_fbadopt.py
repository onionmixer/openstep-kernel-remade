#!/usr/bin/env python3
"""test_m4_sparc_fbadopt.py -- plan 987: tests of m4_sparc_fbadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_fbadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
F4 = ['fbutil', 'cg14', 'sx', 's24']
KEY = {'fbutil': 'U', 'cg14': 'C', 'sx': 'X', 's24': 'S'}


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_f4_lines(self):
        runs, exps = A.FBM.commands(A.PROBE_NN)
        r, e = A.f4_lines(runs, exps)
        self.assertEqual((r, e), (runs[2:10], exps[1:5]))
        self.assertEqual(e, ['EXPECT P986p02__%s__%s.o' % (KEY[u], u) for u in F4])
        for j, u in enumerate(F4):
            self.assertTrue(r[2 * j].endswith(' -M src/src/bsd/dev/sparc/%s.c' % u))
            self.assertTrue(r[2 * j + 1].endswith(' -o stage/P986p02__%s__%s.o' % (KEY[u], u)))
        self.assertFalse(any('fball' in l for l in r + e))
        with self.assertRaises(AssertionError):                                  # fball moved to the end
            A.f4_lines(runs[2:] + runs[:2], exps[1:] + exps[:1])
        with self.assertRaises(AssertionError):                                  # only the F4 lines given
            A.f4_lines(runs[2:], exps[1:])
        bad = list(runs); bad[4], bad[6] = runs[6], runs[4]                      # cg14 and sx -M lines swapped
        with self.assertRaises(AssertionError):
            A.f4_lines(bad, exps)

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (526, 264))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V981__', 'V987__') for x in be], e[:260])
        for j, u in enumerate(F4):
            k = 'S4_%03d' % (29 + j)
            self.assertEqual(r[518 + 2 * j], pr[2 * j])
            self.assertEqual(r[519 + 2 * j], pr[2 * j + 1].replace('stage/P986p02__%s__%s.o' % (KEY[u], u), 'stage/V987__%s__%s.o' % (k, u)))
            self.assertEqual(e[260 + j], 'EXPECT V987__%s__%s.o' % (k, u))
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P986p01__U__fbutil.o'] + pe[1:])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V981__S4_028__scsi_resource.o', 'V981__S4_028__scsi_resourceX.o'), pr, pe)
        bad = list(pr); bad[3] = bad[3].replace('src/src/bsd/dev/sparc/cg14.c', 'src/src/bsd/dev/sparc/fball.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr[:6], pe)
        with self.assertRaises(AssertionError):                                  # a P986 name left in a base line
            A.adopt_lines(base.replace('V981__S4_028__scsi_resource.o', 'P986__S4_028__scsi_resource.o'), pr, pe)

    def test_overlay_pins(self):
        self.assertEqual(A.UNITS, [('fbutil', 'S4_029'), ('cg14', 'S4_030'), ('sx', 'S4_031'), ('s24', 'S4_032')])
        for u, k in A.UNITS:
            p = open(A.FBM.cand(A.PROBE_NN, u), 'rb').read()
            self.assertTrue(hashlib.sha256(p).hexdigest().startswith(A.OVL_SHA[u]))
            self.assertEqual(open(A.OVL[u], 'rb').read(), p)
            self.assertEqual(A.NAMES[u], [n for n, a, s in A.FBM.U[u]['funcs']])
        self.assertEqual(A.PROBE_J, {'fbutil': 1, 'cg14': 2, 'sx': 3, 's24': 4})
        self.assertEqual(sum(len(v) for v in A.NAMES.values()), 8)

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
        names = ['n%d' % i for i in range(8)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, True), (442, {'OBJECT_MATCH': 417, 'CODE_BSS_INFERRED': 25}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, names, False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (434, {'OBJECT_MATCH': 409, 'CODE_BSS_INFERRED': 25}))

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK44)
        after = list(before)
        after[45] = before[45] + ' fb 조각(가) ' + ' '.join(A.NEW5) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK44[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 다른 문장 ' + ' '.join(A.NEW5)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' fb 조각(가) ' + ' '.join(A.NEW5[:4])
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK44), 44)
        self.assertEqual(A.TOK44[-2:], ('`sparc/src/bsd/dev/sparc/scsi_resource.c`', '`--plan 981`'))
        self.assertEqual(A.NEW5, ('`sparc/src/bsd/dev/sparc/fbutil.c`', '`sparc/src/bsd/dev/sparc/cg14.c`', '`sparc/src/bsd/dev/sparc/sx.c`',
                                  '`sparc/src/bsd/dev/sparc/s24.c`', '`--plan 987`'))

    def test_readme_now(self):                                                   # the written README against its plan 987 backup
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
