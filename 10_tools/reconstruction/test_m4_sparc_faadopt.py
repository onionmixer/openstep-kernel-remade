#!/usr/bin/env python3
"""tests of m4_sparc_faadopt.py (plan 1023): the p04 comparison and its rejections, command lines, bss grade, unit rule, README, document rows."""
import os, sys, copy, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import macho_obj
import m4_sparc_fam as X
import m4_sparc_faadopt as F


def load(u):
    d = F.rb(F.p04obj(u))
    return macho_obj.parse(d), d


class T(unittest.TestCase):
    def test_same_but_commons(self):
        ob, d = load('mb_machdep')
        ok = lambda n, nd=d: F.same_but_commons(n, nd, ob, d)
        self.assertEqual(ok(ob), (True, []))
        com = [y for y in ob['symbols'] if y['kind'] == 'COMMON']
        self.assertEqual(sorted(y['name'] for y in com), sorted(X.HEADER_COMMONS))
        n = copy.deepcopy(ob)                                            # one COMMON gone: permitted and reported
        n['symbols'] = [y for y in n['symbols'] if y['name'] != '_master_cpu']
        self.assertEqual(ok(n), (True, ['_master_cpu']))

        def bad(change, nd=d):
            m = copy.deepcopy(ob)
            change(m)
            self.assertFalse(ok(m, nd)[0])
        first = lambda m, k: next(y for y in m['symbols'] if y['kind'] == k and not y['stab'])
        bad(lambda m: first(m, 'COMMON').update(value=first(m, 'COMMON')['value'] + 4))          # COMMON size
        bad(lambda m: first(m, 'COMMON').update(name='_other'))                                  # a COMMON p04 does not have
        bad(lambda m: m['symbols'].append(dict(first(m, 'COMMON'), index=9999)))                 # twice
        bad(lambda m: first(m, 'UNDF').update(name='_other'))                                    # undefined name
        bad(lambda m: m['symbols'].remove(first(m, 'UNDF')) if first(m, 'UNDF')['index'] not in
            {r['symbolnum'] for s in m['sections'] for r in s['relocs'] if not r.get('scattered') and r.get('extern')} else first(m, 'UNDF').update(name='_x'))
        bad(lambda m: first(m, 'SECT').update(value=first(m, 'SECT')['value'] + 4))              # definition moved
        bad(lambda m: m.update(flags=m['flags'] ^ 1))                                            # header
        bad(lambda m: m.update(cpusubtype=m['cpusubtype'] + 1))
        bss = lambda m: next(s for s in m['sections'] if s['sectname'] == '__bss')
        bad(lambda m: bss(m).update(size=bss(m)['size'] + 4))                                    # bss size
        text = lambda m: next(s for s in m['sections'] if s['sectname'] == '__text')
        bad(lambda m: text(m)['relocs'][0].update(address=text(m)['relocs'][0]['address'] + 4))
        bad(lambda m: text(m)['relocs'].reverse())                                               # order
        bad(lambda m: text(m)['relocs'].append(dict(text(m)['relocs'][-1])))                     # one more
        ext = lambda m: next(r for r in text(m)['relocs'] if not r.get('scattered') and r.get('extern'))
        bad(lambda m: ext(m).update(symbolnum=first(m, 'COMMON')['index']))                      # a relocation uses a COMMON
        x = bytearray(d)
        x[text(ob)['offset'] + 8] ^= 1                                                           # one text byte
        bad(lambda m: None, bytes(x))

    def test_pair_payload(self):
        ob, d = load('mb_machdep')
        import sparc_reloc as R
        m = copy.deepcopy(ob)
        t = next(s for s in m['sections'] if s['sectname'] == '__text')
        pr = [pair for i, r, pair in R.entries(t['relocs']) if pair is not None]
        self.assertTrue(pr)
        p = pr[0] if isinstance(pr[0], dict) else t['relocs'][pr[0]]
        k = 'address' if 'address' in p else 'value'
        p[k] += 4
        self.assertFalse(F.same_but_commons(m, d, ob, d)[0])

    def test_lines(self):
        r, e = F.probe_lines('01')
        self.assertEqual((len(r), len(e)), (10, 5))
        p4 = X.commands('04')[0]
        for a, b in zip(r, p4):
            self.assertLessEqual(sum(x != y for x, y in zip(a.split(), b.split())), 1)
            self.assertEqual(len(a.split()), len(b.split()))
        R, E = F.lines_now()
        self.assertEqual((len(R), len(E), E[-1], E[280]), (568, 285, 'EXPECT V1023__S4_053__vik.o', 'EXPECT V1023__S4_049__ipltospl.o'))
        self.assertRaises(AssertionError, F.adopt_lines, open(F.BASE_CMD[0]).read().replace('EXPECT ' + F.BASE_LAST, 'EXPECT x.o'), r, e, '01')
        self.assertRaises(AssertionError, F.adopt_lines, open(F.BASE_CMD[0]).read(), r, e[::-1], '01')
        self.assertRaises(AssertionError, F.check_nn, '04')

    def test_bss(self):
        z = dict(problems=[], checks=dict(a=True), candidate=[X.B0, X.B1], negative_check=dict(detected=True))
        self.assertEqual(F.bss_classify(z, [], 'reference-inferred'), (True, 'CODE+BSS_INFERRED'))
        for zz, ov, c in ((z, ['x'], 'reference-inferred'), (z, None, 'reference-inferred'), (z, [], 'fail'), (dict(z, problems=['p']), [], 'reference-inferred'),
                          (dict(z, checks=dict(a=False)), [], 'reference-inferred'), (dict(z, checks={}), [], 'reference-inferred'),
                          (dict(z, candidate=[X.B0 + 4, X.B1]), [], 'reference-inferred'), (dict(z, negative_check=dict(detected=False)), [], 'reference-inferred')):
            self.assertEqual(F.bss_classify(zz, ov, c), (False, None))
        self.assertEqual(len(F.others36()), 36)

    def test_unit_ok(self):
        u = dict(equal_probe=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], equal_p04=True, status='supported', data=dict(ok=True), supported=True, bss=None)
        m = dict(u, status='text and data supported, bss unverified', supported=False, bss_only_unverified=True, bss=dict(classification='CODE+BSS_INFERRED'))
        self.assertTrue(F.unit_ok('vik', u) and F.unit_ok('mb_machdep', m))
        self.assertFalse(F.unit_ok('vik', m) or F.unit_ok('mb_machdep', u))
        for k, v in (('equal_probe', False), ('logs_equal_probe', False), ('stderr_empty', False), ('cmd_status', ['0', '1']), ('equal_p04', False), ('data', dict(ok=False))):
            self.assertFalse(F.unit_ok('vik', dict(u, **{k: v})), k)
            self.assertFalse(F.unit_ok('mb_machdep', dict(m, **{k: v})), k)
        self.assertFalse(F.unit_ok('mb_machdep', dict(m, bss=dict(classification=None))))
        S = {k: True for k in F.ACCEPT_KEYS}
        self.assertTrue(F.accept(S))
        for k in F.ACCEPT_KEYS:
            self.assertFalse(F.accept(dict(S, **{k: False})))
            self.assertFalse(F.accept({a: b for a, b in S.items() if a != k}))

    def test_documents(self):
        rd = lambda p: open(p, encoding='utf-8').read().split('\n')
        a, b = rd(F.README), rd(F.README_BEFORE)
        self.assertTrue(F.readme_ok(a, b))
        self.assertFalse(F.readme_ok(b, b))
        c = list(a); c[3] += 'x'
        self.assertFalse(F.readme_ok(c, b))
        c = list(a); c[45] += ' `--plan 1018`'
        self.assertFalse(F.readme_ok(c, b))
        rows = [l.split('\t') for l in rd('07_kernel/PROVENANCE.tsv') if l]
        md = rd('07_kernel/MODIFICATIONS.md')
        for u in F.UNITS:
            self.assertTrue(F.provenance_ok(rows, u, F.sha(F.OVL[u])) and F.modifications_ok(md, u))
            self.assertFalse(F.provenance_ok(rows, u, '0' * 64))
            self.assertFalse(F.provenance_ok(rows + [x for x in rows if x[0] == F.OVL[u]], u, F.sha(F.OVL[u])))
            self.assertFalse(F.modifications_ok([l for l in md if F.REL[u] not in l], u))
        self.assertTrue(F.texts_ok('01'))

    def test_ledger(self):
        om = [a for u in F.UNITS if u != F.BSS_UNIT for a, b, c in X.spec(u)['funcs']]
        cb = [a for a, b, c in X.spec(F.BSS_UNIT)['funcs'] if a not in X.UNNAMED]
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, om, cb, True), (596, {'OBJECT_MATCH': 531, 'CODE_BSS_INFERRED': 65}))
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, om, cb, False), (None, None))


if __name__ == '__main__':
    unittest.main()
