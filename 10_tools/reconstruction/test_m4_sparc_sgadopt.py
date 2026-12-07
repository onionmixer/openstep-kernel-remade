#!/usr/bin/env python3
"""test_m4_sparc_sgadopt.py -- plan 989: tests of m4_sparc_sgadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_sgadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_probe_lines(self):
        r, e = A.probe_lines()
        self.assertEqual(len(r), 2)
        self.assertEqual(e, ['EXPECT P988p05__G__unix_signal.o'])
        self.assertTrue(r[0].endswith(' -M src/src/machdep/sparc/unix_signal.c'))
        self.assertTrue(r[1].endswith(' -c src/src/machdep/sparc/unix_signal.c -o stage/P988p05__G__unix_signal.o'))

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (528, 265))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V987__', 'V989__') for x in be], e[:264])
        self.assertEqual(r[526], pr[0])
        self.assertEqual(r[527], pr[1].replace('stage/P988p05__G__unix_signal.o', 'stage/V989__S4_033__unix_signal.o'))
        self.assertEqual(e[264], 'EXPECT V989__S4_033__unix_signal.o')
        p4r, p4e = A.SG.commands('04')                                  # another iteration's lines
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, p4r, p4e)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P988p04__G__unix_signal.o'])
        with self.assertRaises(AssertionError):                                  # base last name changed
            A.adopt_lines(base.replace('V987__S4_032__s24.o', 'V987__S4_032__s24X.o'), pr, pe)
        with self.assertRaises(AssertionError):                                  # one probe line only
            A.adopt_lines(base, pr[:1], pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/machdep/sparc/unix_signal.c', 'src/src/machdep/sparc/next_exception.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):                                  # a P988 name left in a base line
            A.adopt_lines(base.replace('V987__S4_032__s24.o', 'P988__S4_032__s24.o'), pr, pe)

    def test_overlay_pins(self):
        self.assertEqual(A.UNITS, [('unix_signal', 'S4_033')])
        p = open(A.SG.cand(A.PROBE_NN, 'unix_signal'), 'rb').read()
        self.assertTrue(hashlib.sha256(p).hexdigest().startswith(A.OVL_SHA['unix_signal']))
        self.assertEqual(open(A.OVL['unix_signal'], 'rb').read(), p)
        self.assertEqual(A.OVL['unix_signal'], '07_kernel/v183.34/sparc/src/machdep/sparc/unix_signal.c')
        self.assertEqual(A.NAMES['unix_signal'], [n for n, a, s in A.SG.U['unix_signal']['funcs']])
        self.assertEqual(A.PROBE_J, {'unix_signal': 0})
        self.assertEqual(A.probe_out('unix_signal'), 'P988p05__G__unix_signal.o')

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
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, ['_sendsig', '_sigreturn'], True), (444, {'OBJECT_MATCH': 419, 'CODE_BSS_INFERRED': 25}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, ['_sendsig', '_sigreturn'], False), (None, None))
        self.assertEqual(A.LEDGER_BEFORE, (442, {'OBJECT_MATCH': 417, 'CODE_BSS_INFERRED': 25}))

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK49)
        after = list(before)
        after[45] = before[45] + ' 신호 전달 `_sendsig`(가) ' + ' '.join(A.NEW2) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK49[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 다른 문장 ' + ' '.join(A.NEW2)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 신호 전달 `_sendsig`(가) ' + A.NEW2[0]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK49), 49)
        self.assertEqual(A.TOK49[-2:], ('`sparc/src/bsd/dev/sparc/s24.c`', '`--plan 987`'))
        self.assertEqual(A.NEW2, ('`sparc/src/machdep/sparc/unix_signal.c`', '`--plan 989`'))

    def test_readme_now(self):                                                   # the written README against its plan 989 backup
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
