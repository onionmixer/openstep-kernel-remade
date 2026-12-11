#!/usr/bin/env python3
"""test_m4_sparc_ccadopt.py -- plan 1003: tests of m4_sparc_ccadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ccadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
K2 = ['machine_clock', 'fault_copy']
KEY = {'machine_clock': 'C', 'fault_copy': 'F'}


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_probe_lines(self):
        r, e = A.probe_lines()
        self.assertEqual((len(r), len(e)), (4, 2))
        self.assertEqual(e, ['EXPECT N1003n01__%s__%s.o' % (KEY[u], u) for u in K2])
        for j, u in enumerate(K2):
            self.assertTrue(r[2 * j].endswith(' -M src/src/machdep/sparc/%s.c' % u))
            self.assertTrue(r[2 * j + 1].endswith(' -o stage/N1003n01__%s__%s.o' % (KEY[u], u)))
        self.assertFalse(any('clockcopy' in l for l in r + e))

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (550, 276))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V1000__', 'V1003__') for x in be], e[:274])
        for j, u in enumerate(K2):
            k = 'S4_%03d' % (43 + j)
            self.assertEqual(r[546 + 2 * j], pr[2 * j])
            self.assertEqual(r[547 + 2 * j], pr[2 * j + 1].replace('stage/N1003n01__%s__%s.o' % (KEY[u], u), 'stage/V1003__%s__%s.o' % (k, u)))
            self.assertEqual(e[274 + j], 'EXPECT V1003__%s__%s.o' % (k, u))
        with self.assertRaises(AssertionError):                                  # an output name of another iteration
            A.adopt_lines(base, pr, ['EXPECT N1003n02__C__machine_clock.o'] + pe[1:])
        with self.assertRaises(AssertionError):                                  # the base run's last object changed
            A.adopt_lines(base.replace('V1000__S4_042__obio.o', 'V1000__S4_042__obioX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/machdep/sparc/machine_clock.c', 'src/src/machdep/sparc/clockcopy.c')   # the joined unit
        self.assertNotEqual(bad[1], pr[1])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):                                  # one unit only
            A.adopt_lines(base, pr[:2], pe)
        with self.assertRaises(AssertionError):                                  # the units swapped
            A.adopt_lines(base, pr[2:] + pr[:2], pe[1:] + pe[:1])
        with self.assertRaises(AssertionError):                                  # a probe name left in a base line
            A.adopt_lines(base.replace('V1000__S4_042__obio.o', 'N1003__S4_042__obio.o'), pr, pe)
        with self.assertRaises(AssertionError):                                  # the m3p996-cc lines as base
            A.adopt_lines(open('08_build/runs/tools/m3p996-cc.cmd').read(), pr, pe)

    def test_overlay_pins(self):
        self.assertEqual(A.UNITS, [('machine_clock', 'S4_043'), ('fault_copy', 'S4_044')])
        for u, k in A.UNITS:
            p = open(A.N.SRC[u], 'rb').read()
            self.assertTrue(hashlib.sha256(p).hexdigest().startswith(A.OVL_SHA[u]))
            self.assertEqual(open(A.OVL[u], 'rb').read(), p)
            self.assertEqual(A.OVL[u], '07_kernel/v183.34/sparc/src/machdep/sparc/%s.c' % u)
        self.assertEqual(A.PROBE_J, {'machine_clock': 0, 'fault_copy': 1})
        names = {u: [n for n, a, s in A.X.spec(u)['funcs'] if n not in A.X.spec(u)['local_text']] for u in K2}
        self.assertEqual([len(names[u]) for u in K2], [14, 9])
        self.assertEqual(A.X.spec('machine_clock')['local_text'], ['_system_time_stamp'])
        self.assertEqual([(hex(a), s) for n, a, s in A.X.spec('machine_clock')['funcs'] if n == '_system_time_stamp'][0][0], '0xf0097ab4')
        self.assertEqual(A.X.spec('fault_copy')['local_text'], [])
        self.assertEqual(A.BSS_WANT['machine_clock'], [A.X.BSS[0], A.X.BSS[0] + A.X.BSS[1]])

    def test_bss_classify(self):
        un = 'machine_clock'
        z = dict(problems=[], checks={'a': True, 'b': True}, candidate=list(A.BSS_WANT[un]), negative_check={'detected': True})
        self.assertEqual(A.bss_classify(un, z, [], 'reference-inferred'), (True, 'CODE+BSS_INFERRED'))
        for uu, zz, ov, c in ((un, dict(z, problems=['x']), [], 'reference-inferred'), (un, dict(z, checks={'a': False}), [], 'reference-inferred'),
                              (un, dict(z, candidate=[0xf0131468, 0xf0131490]), [], 'reference-inferred'),
                              (un, z, ['V1000__S4_040__memlist.o'], 'reference-inferred'),
                              (un, dict(z, negative_check={'detected': False}), [], 'reference-inferred'), (un, z, [], 'unverified'),
                              (un, z, [], 'reference-inferred-single'), (un, dict(z, checks={}), [], 'reference-inferred'),
                              (un, z, None, 'reference-inferred'), ('fault_copy', z, [], 'reference-inferred')):
            self.assertEqual(A.bss_classify(uu, zz, ov, c), (False, None), (uu, ov, c))

    def _u(self, un):
        u = dict(code_equal_probe=True, code_equal_p07=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], const=dict(ok=True),
                 commons=[['_master_cpu', 8]], text_const_supported=True, status=A.STATUS_WANT[un], supported=un not in A.BSS_UNITS,
                 bss_only_unverified=un in A.BSS_UNITS)
        u['bss'] = dict(ok=True, classification='CODE+BSS_INFERRED') if un in A.BSS_UNITS else None
        return u

    def test_unit_ok(self):
        for un in K2:
            self.assertTrue(A.unit_ok(un, self._u(un)), un)
            for k, v in (('code_equal_probe', False), ('code_equal_p07', False), ('logs_equal_probe', False), ('stderr_empty', False),
                         ('cmd_status', ['0', '1']), ('cmd_status', None), ('const', dict(ok=False)), ('const', None), ('commons', []),
                         ('commons', [['_master_cpu', 4]]), ('commons', [['_master_cpu', 8], ['_x', 4]]), ('commons', None),
                         ('text_const_supported', False), ('status', 'not supported'), ('status', 'gate')):
                u = self._u(un); u[k] = v
                self.assertFalse(A.unit_ok(un, u), (un, k))
        un = 'machine_clock'
        for k, v in (('supported', True), ('bss_only_unverified', False), ('bss', None), ('bss', dict(ok=False, classification='CODE+BSS_INFERRED')),
                     ('bss', dict(ok=True, classification=None)), ('status', 'supported')):
            u = self._u(un); u[k] = v
            self.assertFalse(A.unit_ok(un, u), (un, k))
        self.assertFalse(A.unit_ok('fault_copy', self._u(un)))
        un = 'fault_copy'
        for k, v in (('supported', False), ('bss', dict(ok=True, classification='CODE+BSS_INFERRED')), ('status', A.X.STATUS_BSS)):
            u = self._u(un); u[k] = v
            self.assertFalse(A.unit_ok(un, u), (un, k))
        self.assertFalse(A.unit_ok('machine_clock', self._u(un)))
        self.assertFalse(A.unit_ok('clockcopy', self._u('machine_clock')))

    def test_ledger_others(self):
        om, cbi = ['o%d' % i for i in range(9)], ['c%d' % i for i in range(14)]
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, om, cbi, True), (514, {'OBJECT_MATCH': 453, 'CODE_BSS_INFERRED': 61}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, om, cbi, False), (None, None))
        with self.assertRaises(AssertionError):
            A.ledger(A.LEDGER_BEFORE, om, om[:1], True)
        self.assertEqual(A.LEDGER_BEFORE, (491, {'OBJECT_MATCH': 444, 'CODE_BSS_INFERRED': 47}))
        r1000 = json.load(open(A.REC1000[0]))
        self.assertEqual((r1000['summary']['m4_ledger']['accepted'], r1000['summary']['m4_ledger']['by_grade']), A.LEDGER_BEFORE)
        o = A.others35(json.load(open(A.KA.REC923[0])), json.load(open(A.KA.REC964[0])), json.load(open(A.KA.REC981[0])),
                       json.load(open(A.PPA.REC994[0])), r1000)
        self.assertEqual(len(o), 35)
        self.assertEqual(o[-2:], [(0xf013178c, 0xf0131798, 'V1000__S4_039__peekpoke.o'), (0xf0131798, 0xf013179c, 'V1000__S4_040__memlist.o')])
        import m5_sparc_minimon as MM
        self.assertEqual(MM.overlaps(A.BSS_WANT['machine_clock'], o), [])
        bad = json.loads(json.dumps(r1000)); bad['summary']['units']['memlist']['bss']['classification'] = None
        with self.assertRaises(AssertionError):
            A.others35(json.load(open(A.KA.REC923[0])), json.load(open(A.KA.REC964[0])), json.load(open(A.KA.REC981[0])),
                       json.load(open(A.PPA.REC994[0])), bad)

    def test_notice(self):
        ppc = open(A.PPC[0], 'rb').read()
        self.assertTrue(hashlib.sha256(ppc).hexdigest().startswith(A.PPC[1]))
        good = open(A.OVL['fault_copy'], 'rb').read()
        self.assertTrue(A.notice_check(good, ppc))
        L = good.split(b'\n')
        for i, rep in ((0, b'/* x */'), (22, b''), (23, b'x'), (24, A.MODLINE.replace(b'12-11', b'12-07')), (25, b'x'), (26, b'x'), (47, b'x'), (48, b'x')):
            bad = list(L); bad[i] = rep
            self.assertFalse(A.notice_check(b'\n'.join(bad), ppc), i)
        self.assertFalse(A.notice_check(open(A.OVL['machine_clock'], 'rb').read(), ppc))
        self.assertFalse(A.notice_check(b'\n'.join(L[:40]), ppc))
        self.assertEqual(L[4].rstrip(), L[4][:len(L[4].rstrip())])                # the ppc trailing blanks are kept as in ppc
        self.assertEqual(L[4], ppc.split(b'\n')[4])

    def test_decision_provenance(self):
        dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
        self.assertTrue(A.decision_ok(dl))
        self.assertFalse(A.decision_ok([l for l in dl if not l.startswith('| D341 |')]))
        self.assertFalse(A.decision_ok([l.replace('K2 두 파일로', 'K1 한 파일로') for l in dl]))
        self.assertFalse(A.decision_ok(dl + [l for l in dl if l.startswith('| D340 |')]))
        prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
        for u, k in A.UNITS:
            h = hashlib.sha256(open(A.OVL[u], 'rb').read()).hexdigest()
            self.assertTrue(A.provenance_ok(prov, u, A.OVL[u], h), u)
            self.assertFalse(A.provenance_ok(prov, u, A.OVL[u], '0' * 64), u)
            self.assertFalse(A.provenance_ok(prov + [r for r in prov if r[0] == A.OVL[u]], u, A.OVL[u], h), u)
            other = 'fault_copy' if u == 'machine_clock' else 'machine_clock'
            self.assertFalse(A.provenance_ok(prov, other, A.OVL[u], h), u)
            bad = [r[:6] + [r[6] + '; x'] if r[0] == A.OVL[u] else r for r in prov]
            self.assertFalse(A.provenance_ok(bad, u, A.OVL[u], h), u)

    def test_readme(self):
        before = ['e%d' % i for i in range(61)]
        before[45] = 'x ' + ' '.join(A.TOK64)
        after = list(before)
        after[45] = before[45] + ' 시계·복사 조각(가) ' + ' '.join(A.NEW3) + ' 끝.'
        self.assertTrue(A.readme_sentence_ok(after, before))
        bad = list(after); bad[45] = bad[45] + ' ' + A.TOK64[-1]
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' peek/poke 조각(가) ' + ' '.join(A.NEW3)
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[3] = 'changed'
        self.assertFalse(A.readme_sentence_ok(bad, before))
        bad = list(after); bad[45] = before[45] + ' 시계·복사 조각(가) ' + ' '.join(A.NEW3[:2])
        self.assertFalse(A.readme_sentence_ok(bad, before))
        self.assertFalse(A.readme_sentence_ok(after[:60], before))
        self.assertEqual(len(A.TOK64), 64)
        self.assertEqual(A.TOK64[-1], '`--plan 1000`')
        self.assertEqual(A.NEW3, ('`sparc/src/machdep/sparc/machine_clock.c`', '`sparc/src/machdep/sparc/fault_copy.c`', '`--plan 1003`'))

    def test_readme_now(self):                                                   # the written README against its plan 1003 backup
        self.assertTrue(A.readme_sentence_ok(open(A.README, encoding='utf-8').read().split('\n'),
                                             open(A.README_BEFORE, encoding='utf-8').read().split('\n')))

    def test_evidence_diff_now(self):
        rc, err, out = A.evidence_diff()
        self.assertEqual((rc, err), (1, b''))
        self.assertEqual(open(A.EVD, 'rb').read(), out)

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        self.assertEqual(len(A.ACCEPT_KEYS), 13)
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            self.assertFalse(A.accept(dict(S, **{k: 1})), k)


if __name__ == '__main__':
    unittest.main(verbosity=2)
