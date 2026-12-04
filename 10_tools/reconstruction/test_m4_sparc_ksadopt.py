#!/usr/bin/env python3
"""test_m4_sparc_ksadopt.py -- plan 964: tests of m4_sparc_ksadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ksadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (502, 252))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V961__', 'V964__') for x in be], e[:250])
        self.assertEqual(r[498], pr[0])
        self.assertEqual(r[500], pr[2])
        self.assertEqual(r[499], pr[1].replace('stage/P963p02__K1__kern_softint.o', 'stage/V964__S4_019__kern_softint.o'))
        self.assertEqual(r[501], pr[3].replace('stage/P963p02__K2__machdep.o', 'stage/V964__S4_020__machdep.o'))
        self.assertEqual(e[250:], ['EXPECT V964__S4_019__kern_softint.o', 'EXPECT V964__S4_020__machdep.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P963p01__K1__kern_softint.o', pe[1]])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V961__S4_018__zsasm.o', 'V961__S4_018__zsasmX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/machdep/sparc/kern_softint.c', 'src/src/machdep/sparc/kern_softintX.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)

    def test_blanks(self):
        old = open('scratch/p963/iter/p02/machdep.c', 'rb').read()
        new = open('scratch/p964/machdep.c', 'rb').read()
        self.assertTrue(A.blanks_restored(new, old))
        self.assertFalse(A.blanks_restored(old, old))
        self.assertFalse(A.blanks_restored(new + b'x', old))
        L = new.split(b'\n'); L[13] = L[13][:-1]                         # one restored blank missing
        self.assertFalse(A.blanks_restored(b'\n'.join(L), old))
        L = new.split(b'\n'); L[60] = L[60] + b' '                       # an extra blank elsewhere
        self.assertFalse(A.blanks_restored(b'\n'.join(L), old))

    def _z(self):
        return dict(problems=[], checks={'a': True, 'b': True}, candidate=list(A.BSS_WANT), negative_check=dict(detected=True))

    def test_bss_classify(self):
        self.assertEqual(A.bss_classify(self._z(), [], 'reference-inferred'), (True, 'CODE+BSS_INFERRED'))
        self.assertEqual(A.bss_classify(self._z(), [], 'reference-inferred-single'), (False, None))
        self.assertEqual(A.bss_classify(self._z(), ['x.o'], 'reference-inferred'), (False, None))
        z = self._z(); z['checks']['b'] = False
        self.assertEqual(A.bss_classify(z, [], 'reference-inferred'), (False, None))
        z = self._z(); z['candidate'] = [0xf013149c, 0xf01314a0]
        self.assertEqual(A.bss_classify(z, [], 'reference-inferred'), (False, None))
        z = self._z(); z['problems'] = ['p']
        self.assertEqual(A.bss_classify(z, [], 'reference-inferred'), (False, None))
        z = self._z(); z['negative_check']['detected'] = False
        self.assertEqual(A.bss_classify(z, [], 'reference-inferred'), (False, None))

    def _u(self, unit):
        u = dict(code_equal_probe=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], data=dict(ok=True), status=A.STATUS_WANT[unit])
        if unit == 'kern_softint':
            u.update(supported=True, bss_only_unverified=False, text_data_supported=True)
        else:
            u.update(supported=False, bss_only_unverified=True, text_data_supported=True, bss=dict(classification='CODE+BSS_INFERRED'))
        return u

    def test_unit_ok(self):
        for unit in ('kern_softint', 'machdep'):
            self.assertTrue(A.unit_ok(unit, self._u(unit)), unit)
            for k, v in (('code_equal_probe', False), ('logs_equal_probe', False), ('stderr_empty', False), ('cmd_status', ['0', '1']),
                         ('data', dict(ok=False)), ('status', 'not supported')):
                u = self._u(unit); u[k] = v
                self.assertFalse(A.unit_ok(unit, u), (unit, k))
        u = self._u('machdep'); u['bss'] = dict(classification=None)          # bss inference failed
        self.assertFalse(A.unit_ok('machdep', u))
        u = self._u('machdep'); del u['bss']
        self.assertFalse(A.unit_ok('machdep', u))
        u = self._u('machdep'); u['bss_only_unverified'] = False
        self.assertFalse(A.unit_ok('machdep', u))
        self.assertFalse(A.unit_ok('kern_softint', dict(self._u('kern_softint'), supported=False)))
        self.assertFalse(A.unit_ok('machdep', dict(self._u('machdep'), status='supported', supported=True)))   # K2 must be the bss form

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK26)
        after = list(before)
        after[45] = before[45] + ' `kern_softint` 구간 묶음은 ' + ' '.join(A.NEW3) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK26[0]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 다른 문장 ' + ' '.join(A.NEW3)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' `kern_softint` 구간 묶음은 ' + ' '.join(A.NEW3[:2])
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))

    def test_others(self):
        r = json.load(open(A.REC923[0]))
        o = A.bss_others(r)
        self.assertEqual(len(o), 30)
        self.assertIn(A.NSTIMER_OBJ, [x[2] for x in o])
        self.assertEqual(A.neighbours(A.BSS_WANT, o), dict(below=['0xf0131250', '0xf0131268', 'V815__L2_373__vol.o'],
                                                          above=['0xf0133050', '0xf01330a0', 'V815__L2_358__generalFuncs.o']))
        bad = copy.deepcopy(r); bad['bss_others'] = bad['bss_others'][:-1]
        with self.assertRaises(AssertionError):
            A.bss_others(bad)
        self.assertEqual(A.norm('V815__L2_373__vol.o'), 'L2_373__vol.o')
        self.assertEqual(A.norm('L2_324__kalloc.o'), 'L2_324__kalloc.o')

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
