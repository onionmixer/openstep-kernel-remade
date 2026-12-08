#!/usr/bin/env python3
"""test_m4_sparc_ppadopt.py -- plan 1000: tests of m4_sparc_ppadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ppadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
F4 = ['peekpoke', 'memlist', 'devpath', 'obio']
KEY = {'peekpoke': 'P', 'memlist': 'M', 'devpath': 'D', 'obio': 'O'}


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_f4_lines(self):
        runs, exps = A.PPM.commands(A.PROBE_NN)
        self.assertEqual((len(runs), len(exps)), (14, 7))
        r, e = A.f4_lines(runs, exps)
        self.assertEqual((r, e), (runs[:8], exps[:4]))
        self.assertEqual(e, ['EXPECT P999p03__%s__%s.o' % (KEY[u], u) for u in F4])
        for j, u in enumerate(F4):
            self.assertTrue(r[2 * j].endswith(' -M src/src/bsd/dev/sparc/%s.c' % u))
            self.assertTrue(r[2 * j + 1].endswith(' -o stage/P999p03__%s__%s.o' % (KEY[u], u)))
        self.assertFalse(any(x in l for l in r + e for x in ('peekmem', 'memdev', 'devobio')))
        with self.assertRaises(AssertionError):                                  # only the F4 lines given
            A.f4_lines(runs[:8], exps[:4])
        with self.assertRaises(AssertionError):                                  # the joined units first
            A.f4_lines(runs[8:] + runs[:8], exps[4:] + exps[:4])
        bad = list(runs); bad[0], bad[2] = runs[2], runs[0]                      # peekpoke and memlist -M lines swapped
        with self.assertRaises(AssertionError):
            A.f4_lines(bad, exps)
        bad = list(runs); bad[6], bad[8] = runs[8], runs[6]                      # obio -M line replaced by the peekmem one
        with self.assertRaises(AssertionError):
            A.f4_lines(bad, exps)

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (546, 274))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V996__', 'V1000__') for x in be], e[:270])
        for j, u in enumerate(F4):
            k = 'S4_%03d' % (39 + j)
            self.assertEqual(r[538 + 2 * j], pr[2 * j])
            self.assertEqual(r[539 + 2 * j], pr[2 * j + 1].replace('stage/P999p03__%s__%s.o' % (KEY[u], u), 'stage/V1000__%s__%s.o' % (k, u)))
            self.assertEqual(e[270 + j], 'EXPECT V1000__%s__%s.o' % (k, u))
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P999p02__P__peekpoke.o'] + pe[1:])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V996__S4_038__dma.o', 'V996__S4_038__dmaX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/bsd/dev/sparc/peekpoke.c', 'src/src/bsd/dev/sparc/peekmem.c')   # a joined unit compiled
        self.assertNotEqual(bad[1], pr[1])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr[:6], pe)
        with self.assertRaises(AssertionError):                                  # a P999 name left in a base line
            A.adopt_lines(base.replace('V996__S4_038__dma.o', 'P999__S4_038__dma.o'), pr, pe)

    def test_overlay_pins(self):
        self.assertEqual(A.UNITS, [('peekpoke', 'S4_039'), ('memlist', 'S4_040'), ('devpath', 'S4_041'), ('obio', 'S4_042')])
        for u, k in A.UNITS:
            p = open(A.PPM.cand(A.PROBE_NN, u), 'rb').read()
            self.assertTrue(hashlib.sha256(p).hexdigest().startswith(A.OVL_SHA[u]))
            self.assertEqual(open(A.OVL[u], 'rb').read(), p)
            self.assertEqual(A.OVL[u], '07_kernel/v183.34/sparc/src/bsd/dev/sparc/%s.c' % u)
        self.assertEqual(A.PROBE_J, {'peekpoke': 0, 'memlist': 1, 'devpath': 2, 'obio': 3})
        names = {u: [n for n, a, s in A.PPM.spec(u)['funcs'] if n not in A.PPM.spec(u)['local_text']] for u in F4}
        self.assertEqual([len(names[u]) for u in F4], [6, 2, 9, 2])
        self.assertEqual(len(A.PPM.spec('devpath')['local_text']), 5)

    def test_bss_classify(self):
        for un in A.BSS_UNITS:
            z = dict(problems=[], checks={'a': True, 'b': True}, candidate=list(A.BSS_WANT[un]), negative_check={'detected': True})
            self.assertEqual(A.bss_classify(un, z, [], 'reference-inferred'), (True, 'CODE+BSS_INFERRED'))
            other = A.BSS_WANT['memlist' if un == 'peekpoke' else 'peekpoke']
            for uu, zz, ov, c in ((un, dict(z, problems=['x']), [], 'reference-inferred'), (un, dict(z, checks={'a': False}), [], 'reference-inferred'),
                                  (un, dict(z, candidate=list(other)), [], 'reference-inferred'), (un, z, ['V1000__S4_039__peekpoke.o'], 'reference-inferred'),
                                  (un, dict(z, negative_check={'detected': False}), [], 'reference-inferred'), (un, z, [], 'unverified'),
                                  (un, z, [], 'reference-inferred-single'), (un, dict(z, checks={}), [], 'reference-inferred'),
                                  (un, z, None, 'reference-inferred'), ('devpath', z, [], 'reference-inferred')):
                self.assertEqual(A.bss_classify(uu, zz, ov, c), (False, None), (uu, ov, c))
        self.assertEqual(A.BSS_WANT['peekpoke'][1], A.BSS_WANT['memlist'][0])        # touching, not overlapping

    def test_overlap_touching(self):
        import m5_sparc_minimon as MM
        p = (A.BSS_WANT['peekpoke'][0], A.BSS_WANT['peekpoke'][1], 'P')
        self.assertEqual(MM.overlaps(A.BSS_WANT['memlist'], [p]), [])
        self.assertEqual(MM.overlaps([A.BSS_WANT['memlist'][0] - 4, A.BSS_WANT['memlist'][1]], [p]), ['P'])

    def _u(self, un):
        u = dict(code_equal_probe=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], data=dict(ok=True), commons=[],
                 text_data_supported=True, status=A.STATUS_WANT[un], supported=un not in A.BSS_UNITS, bss_only_unverified=un in A.BSS_UNITS)
        u['bss'] = dict(ok=True, classification='CODE+BSS_INFERRED') if un in A.BSS_UNITS else None
        return u

    def test_unit_ok(self):
        for un in F4:
            self.assertTrue(A.unit_ok(un, self._u(un)), un)
            for k, v in (('code_equal_probe', False), ('logs_equal_probe', False), ('stderr_empty', False), ('cmd_status', ['0', '1']),
                         ('cmd_status', None), ('data', dict(ok=False)), ('data', None), ('commons', [['_x', 4]]), ('commons', None),
                         ('text_data_supported', False), ('status', 'not supported'), ('status', 'gate')):
                u = self._u(un); u[k] = v
                self.assertFalse(A.unit_ok(un, u), (un, k))
        for un in A.BSS_UNITS:
            for k, v in (('supported', True), ('bss_only_unverified', False), ('bss', None), ('bss', dict(ok=False, classification='CODE+BSS_INFERRED')),
                         ('bss', dict(ok=True, classification=None)), ('status', 'supported')):
                u = self._u(un); u[k] = v
                self.assertFalse(A.unit_ok(un, u), (un, k))
            self.assertFalse(A.unit_ok('devpath', self._u(un)), un)              # a bss unit's result under a supported unit
        for un in ('devpath', 'obio'):
            for k, v in (('supported', False), ('bss', dict(ok=True, classification='CODE+BSS_INFERRED')), ('status', A.STATUS_WANT['peekpoke'])):
                u = self._u(un); u[k] = v
                self.assertFalse(A.unit_ok(un, u), (un, k))
            self.assertFalse(A.unit_ok('peekpoke', self._u(un)), un)

    def test_ledger_others(self):
        om, cbi = ['o%d' % i for i in range(11)], ['c%d' % i for i in range(8)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, om, cbi, True), (491, {'OBJECT_MATCH': 444, 'CODE_BSS_INFERRED': 47}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, om, cbi, False), (None, None))
        with self.assertRaises(AssertionError):
            A.ledger(A.LEDGER_BEFORE, om, om[:1], True)
        self.assertEqual(A.LEDGER_BEFORE, (472, {'OBJECT_MATCH': 433, 'CODE_BSS_INFERRED': 39}))
        o = A.others33(json.load(open(A.KA.REC923[0])), json.load(open(A.KA.REC964[0])), json.load(open(A.KA.REC981[0])), json.load(open(A.REC994[0])))
        self.assertEqual(len(o), 33)
        self.assertEqual(o[-1], (0xf0131268, 0xf0131468, 'V994__S4_036__kdp.o'))
        import m5_sparc_minimon as MM
        for un in A.BSS_UNITS:
            self.assertEqual(MM.overlaps(A.BSS_WANT[un], o), [])

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK59)
        after = list(before)
        after[45] = before[45] + ' peek/poke 조각 sparc-356(가) ' + ' '.join(A.NEW5) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK59[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' sparc-354 조각(가) ' + ' '.join(A.NEW5)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' peek/poke 조각 sparc-356(가) ' + ' '.join(A.NEW5[:4])
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK59), 59)
        self.assertEqual(A.TOK59[-3:], ('`sparc/src/bsd/dev/sparc/consconf.c`', '`sparc/src/bsd/dev/sparc/dma.c`', '`--plan 996`'))
        self.assertEqual(A.NEW5, tuple('`sparc/src/bsd/dev/sparc/%s.c`' % u for u in F4) + ('`--plan 1000`',))

    def test_readme_now(self):                                                   # the written README against its plan 1000 backup
        self.assertTrue(A.readme_sentence_ok(open(A.README, encoding='utf-8').read().split('\n'),
                                             open(A.README_BEFORE, encoding='utf-8').read().split('\n')))

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        self.assertIn('bss_set_ok', A.ACCEPT_KEYS)
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
