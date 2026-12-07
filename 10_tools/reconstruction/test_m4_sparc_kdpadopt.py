#!/usr/bin/env python3
"""test_m4_sparc_kdpadopt.py -- plan 994: tests of m4_sparc_kdpadopt.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib, copy, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_kdpadopt as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_lines(self):
        base = open(A.BASE_CMD[0]).read()
        pr, pe = A.probe_lines()
        self.assertEqual(pe, ['EXPECT P993p02__K__kdp.o'])
        r, e = A.adopt_lines(base, pr, pe)
        self.assertEqual((len(r), len(e)), (534, 268))
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        for a, b in zip(br, r):                                         # base lines: only the output word renamed
            wa, wb = a.split(), b.split()
            d = [i for i in range(len(wa)) if wa[i] != wb[i]]
            self.assertEqual(d, [wa.index('-o') + 1] if '-o' in wa else [])
        self.assertEqual([x.replace('V992__', 'V994__') for x in be], e[:267])
        self.assertEqual(r[532], pr[0])
        self.assertEqual(r[533], pr[1].replace('stage/P993p02__K__kdp.o', 'stage/V994__S4_036__kdp.o'))
        self.assertEqual(e[267:], ['EXPECT V994__S4_036__kdp.o'])
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr, ['EXPECT P993p01__K__kdp.o'])                # the p01 output
        with self.assertRaises(AssertionError):
            A.adopt_lines(base.replace('V992__S4_035__ledma.o', 'V992__S4_035__ledmaX.o'), pr, pe)
        bad = list(pr); bad[1] = bad[1].replace('src/src/machdep/sparc/kdp_machdep.c', 'src/src/machdep/sparc/kdp_machdep0.c')
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, bad, pe)
        with self.assertRaises(AssertionError):
            A.adopt_lines(base, pr[:1], pe)
        with self.assertRaises(AssertionError):                                  # a P993 name left in a base line
            A.adopt_lines(base.replace('V992__S4_035__ledma.o', 'P993__S4_035__ledma.o'), pr, pe)

    def test_pins(self):
        p2 = open(A.K.cand('02'), 'rb').read()
        p1 = open(A.K.cand('01'), 'rb').read()
        self.assertTrue(hashlib.sha256(p2).hexdigest().startswith(A.OVL_SHA['kdp']))
        self.assertEqual(open(A.OVL['kdp'], 'rb').read(), p2)
        self.assertEqual(p2.split(b'\n')[-280:], p1.split(b'\n')[9:])
        self.assertEqual(A.UNITS, [('kdp', 'S4_036')])
        self.assertEqual(len(A.NAMES['kdp']), 14)
        self.assertEqual([n for n, a, s in A.UNNAMED['kdp']], A.K.LOCAL_TEXT)
        for x in (A.REC992, A.REC993, A.REC993P02, A.REC923, A.REC964, A.REC981):
            self.assertTrue(hashlib.sha256(open(x[0], 'rb').read()).hexdigest().startswith(x[1]), x[0])
        self.assertTrue(A.check_probe_record(json.load(open(A.REC993[0])), '01', p1))
        self.assertTrue(A.check_probe_record(json.load(open(A.REC993P02[0])), '02', p2))
        self.assertFalse(A.check_probe_record(json.load(open(A.REC993[0])), '01', p2))
        self.assertFalse(A.check_probe_record(json.load(open(A.REC993P02[0])), '01', p2))

    def test_notice(self):
        t = open(A.OVL['kdp'], 'rb').read()
        p = open(A.PPC[0], 'rb').read()
        self.assertTrue(A.notice_check(t, p))
        L = t.split(b'\n')
        for k, v in ((4, L[4].rstrip()), (24, b'/* Modified 2026-12-08: see 07_kernel/MODIFICATIONS.md */'), (30, L[30] + b'x'), (44, b'x')):
            b = list(L); b[k] = v
            self.assertFalse(A.notice_check(b'\n'.join(b), p), k)            # trailing blank of line 5, date, NeXT block, blank line
        self.assertFalse(A.notice_check(open(A.K.cand('01'), 'rb').read(), p))

    def test_bss_classify(self):
        z = dict(problems=[], checks={'a': True, 'b': True}, candidate=list(A.BSS_WANT), negative_check={'detected': True})
        self.assertEqual(A.bss_classify(z, [], 'reference-inferred'), (True, 'CODE+BSS_INFERRED'))
        for zz, ov, c in ((dict(z, problems=['x']), [], 'reference-inferred'), (dict(z, checks={'a': False}), [], 'reference-inferred'),
                          (dict(z, candidate=[0xf0131268, 0xf0131470]), [], 'reference-inferred'), (z, ['V815__L2_373__vol.o'], 'reference-inferred'),
                          (dict(z, negative_check={'detected': False}), [], 'reference-inferred'), (z, [], 'unverified'), (dict(z, checks={}), [], 'reference-inferred')):
            self.assertEqual(A.bss_classify(zz, ov, c), (False, None))

    def _unit(self):
        return dict(code_equal_probe=True, code_equal_p01=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], data={'ok': True},
                    const={'ok': True}, status=A.STATUS_WANT, supported=False, bss_only_unverified=True, text_data_supported=True,
                    bss={'classification': 'CODE+BSS_INFERRED'})

    def test_unit_ok(self):
        u = self._unit()
        self.assertTrue(A.unit_ok(u))
        for k, v in (('code_equal_probe', False), ('code_equal_p01', False), ('logs_equal_probe', False), ('stderr_empty', False),
                     ('cmd_status', ['0', '1']), ('data', {'ok': False}), ('const', {'ok': False}), ('const', None), ('status', 'supported'),
                     ('supported', True), ('bss_only_unverified', False), ('text_data_supported', False), ('bss', {'classification': None})):
            self.assertFalse(A.unit_ok(dict(u, **{k: v})), k)
        uu = dict(u); del uu['code_equal_p01']
        self.assertFalse(A.unit_ok(uu))

    def test_ledger_others(self):
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, ['a'] * 14, True), (463, {'OBJECT_MATCH': 424, 'CODE_BSS_INFERRED': 39}))
        self.assertEqual(A.ledger(A.LEDGER_BEFORE, ['a'] * 14, False), (None, None))
        o = A.others32(json.load(open(A.REC923[0])), json.load(open(A.REC964[0])), json.load(open(A.REC981[0])))
        self.assertEqual(len(o), 32)
        self.assertEqual(o[-1], (0xf013179c, 0xf0131808, 'V981__S4_028__scsi_resource.o'))
        r = json.load(open(A.REC981[0])); r['summary']['units']['scsi_resource']['bss']['classification'] = None
        with self.assertRaises(AssertionError):
            A.others32(json.load(open(A.REC923[0])), json.load(open(A.REC964[0])), r)

    def test_documents(self):
        dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
        self.assertTrue(A.decision_ok(dl))
        self.assertFalse(A.decision_ok([l.replace('| D329 | 사용자 확정(권장안 위임) |', '| D329 | 사용자 확정 |') for l in dl]))
        self.assertFalse(A.decision_ok([l.replace('"kdp 07 반영 계획 (Recommended)"', '"kdp"') for l in dl]))
        self.assertFalse(A.decision_ok(dl + [l for l in dl if l.startswith('| D330 |')]))
        prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
        h = hashlib.sha256(open(A.OVL['kdp'], 'rb').read()).hexdigest()
        self.assertTrue(A.provenance_ok(prov, A.OVL['kdp'], h))
        self.assertFalse(A.provenance_ok(prov, A.OVL['kdp'], '0' * 64))
        bad = [r if r[0] != A.OVL['kdp'] else [r[0], 'authored'] + r[2:] for r in prov]
        self.assertFalse(A.provenance_ok(bad, A.OVL['kdp'], h))
        bad = [r if r[0] != A.OVL['kdp'] else r[:6] + ['; '.join([A.REC993[0], A.REC])] for r in prov]
        self.assertFalse(A.provenance_ok(bad, A.OVL['kdp'], h))
        self.assertFalse(A.provenance_ok(prov + [r for r in prov if r[0] == A.OVL['kdp']], A.OVL['kdp'], h))
        lines = open(A.README, encoding='utf-8').read().split('\n')
        before = open(A.README_BEFORE, encoding='utf-8').read().split('\n')
        self.assertTrue(A.readme_sentence_ok(lines, before))
        self.assertFalse(A.readme_sentence_ok(before, before))
        b2 = list(lines); b2[45] = b2[45].replace('`--plan 994`', '`--plan 995`')
        self.assertFalse(A.readme_sentence_ok(b2, before))
        b2 = list(lines); b2[10] = b2[10] + ' '
        self.assertFalse(A.readme_sentence_ok(b2, before))

    def test_accept(self):
        S = {k: True for k in A.ACCEPT_KEYS}
        self.assertTrue(A.accept(S))
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False})), k)
            s2 = dict(S); del s2[k]
            self.assertFalse(A.accept(s2), k)
        self.assertEqual(len(A.ACCEPT_KEYS), 13)


if __name__ == '__main__':
    unittest.main(verbosity=2)
