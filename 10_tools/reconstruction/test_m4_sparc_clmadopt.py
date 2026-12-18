#!/usr/bin/env python3
"""tests of m4_sparc_clmadopt.py (plan 1026): the p05 comparison and its rejections, command lines, dependency output, unit rule, README, document rows."""
import os, sys, copy, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import macho_obj
import m4_sparc_clm as X
import m4_sparc_clmadopt as F


def load(u):
    d = F.rb(F.p05obj(u))
    return macho_obj.parse(d), d


class T(unittest.TestCase):
    def test_same_as_p05(self):
        for u in F.UNITS:
            ob, d = load(u)
            ok = lambda n, nd=d: F.same_as_p05(u, n, nd, ob, d)
            self.assertEqual(ok(ob), (True, []))
            n = copy.deepcopy(ob)                                        # the unused header COMMON gone: permitted and reported
            n['symbols'] = [y for y in n['symbols'] if y['name'] != '_master_cpu']
            self.assertEqual(ok(n), (True, ['_master_cpu']))

            def bad(change, nd=d):
                m = copy.deepcopy(ob)
                change(m)
                self.assertFalse(ok(m, nd)[0], u)
            first = lambda m, k: next(y for y in m['symbols'] if y['kind'] == k and not y['stab'])
            text = lambda m: next(s for s in m['sections'] if s['sectname'] == '__text')
            ext = lambda m: next(r for r in text(m)['relocs'] if not r.get('scattered') and r.get('extern'))
            hdr = lambda m: next(y for y in m['symbols'] if y['name'] == '_master_cpu')
            bad(lambda m: hdr(m).update(value=4))                                                    # COMMON size
            bad(lambda m: hdr(m).update(name='_other'))                                              # a COMMON p05 does not have
            bad(lambda m: m['symbols'].append(dict(hdr(m), index=9999)))                             # twice
            bad(lambda m: first(m, 'UNDF').update(name='_other'))
            bad(lambda m: first(m, 'SECT').update(value=first(m, 'SECT')['value'] + 4))
            bad(lambda m: m.update(flags=m['flags'] ^ 1))
            bad(lambda m: m.update(cpusubtype=m['cpusubtype'] + 1))
            bad(lambda m: text(m)['relocs'][0].update(address=text(m)['relocs'][0]['address'] + 4))
            bad(lambda m: text(m)['relocs'].reverse())
            bad(lambda m: text(m)['relocs'].append(dict(text(m)['relocs'][-1])))
            bad(lambda m: ext(m).update(symbolnum=hdr(m)['index']))                                  # a relocation uses the header COMMON
            for sect in ('__text', '__data'):
                s = next(q for q in ob['sections'] if q['sectname'] == sect)
                x = bytearray(d)
                x[s['offset'] + s['size'] - 3] ^= 1                                                  # one byte of the section
                bad(lambda m: None, bytes(x))
            for name in X.own_commons(u):                                                            # an own COMMON: size, absence, extern instead
                bad(lambda m: next(y for y in m['symbols'] if y['name'] == name).update(value=X.own_commons(u)[name] + 8))
                bad(lambda m: next(y for y in m['symbols'] if y['name'] == name).update(name='_gone'))
                bad(lambda m: next(y for y in m['symbols'] if y['name'] == name).update(kind='UNDF', value=0))

    def test_pair_payload(self):
        import sparc_reloc as R
        ob, d = load('clock')
        m = copy.deepcopy(ob)
        t = next(s for s in m['sections'] if s['sectname'] == '__text')
        p = [pair for i, r, pair in R.entries(t['relocs']) if pair is not None][0]
        p = p if isinstance(p, dict) else t['relocs'][p]
        p['address' if 'address' in p else 'value'] += 4
        self.assertFalse(F.same_as_p05('clock', m, d, ob, d)[0])

    def test_lines(self):
        r, e = F.probe_lines('01')
        self.assertEqual((len(r), len(e)), (6, 3))
        for a, b in zip(r, X.commands('05')[0]):
            self.assertLessEqual(sum(x != y for x, y in zip(a.split(), b.split())), 1)
            self.assertEqual(len(a.split()), len(b.split()))
        L, E = F.lines_now()
        self.assertEqual((len(L), len(E), E[-1], E[285]), (574, 288, 'EXPECT V1026__S4_056__p4m35_memerr.o', 'EXPECT V1026__S4_054__clock.o'))
        with open(F.BASE_CMD[0]) as f:
            b = f.read()
        self.assertRaises(AssertionError, F.adopt_lines, b.replace('EXPECT ' + F.BASE_LAST, 'EXPECT x.o'), r, e, '01')
        self.assertRaises(AssertionError, F.adopt_lines, b, r, e[::-1], '01')
        self.assertRaises(AssertionError, F.adopt_lines, b, r[:4], e[:2], '01')
        self.assertRaises(AssertionError, F.check_nn, '04')

    def test_dependencies(self):
        st, ok = F.pstage('01'), 'clock.o: src/src/machdep/sparc/clock.c src/src/bsd/sys/time.h \\\n  src/src/kernserv/sparc/spl.h\n'
        self.assertTrue(F.dep_ok_text(ok, 'clock', st)[0])
        for t in ('', 'x.o: src/src/machdep/sparc/clock.c', 'clock.o:', 'clock.o: src/src/bsd/sys/time.h src/src/machdep/sparc/clock.c', ok + ' /usr/include/stdio.h', ok + ' src/src/no_such.h'):
            self.assertFalse(F.dep_ok_text(t, 'clock', st)[0], t)

    def test_unit_ok(self):
        u = dict(equal_probe=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], equal_p05=True, status='supported', data=dict(ok=True), supported=True)
        self.assertTrue(F.unit_ok(u))
        for k, v in (('equal_probe', False), ('logs_equal_probe', False), ('stderr_empty', False), ('cmd_status', ['0', '1']), ('equal_p05', False), ('data', dict(ok=False)),
                     ('data', None), ('supported', False), ('status', 'text and data supported, bss unverified')):
            self.assertFalse(F.unit_ok(dict(u, **{k: v})), k)
        S = {k: True for k in F.ACCEPT_KEYS}
        self.assertTrue(F.accept(S))
        for k in F.ACCEPT_KEYS:
            self.assertFalse(F.accept(dict(S, **{k: False})))
            self.assertFalse(F.accept({a: b for a, b in S.items() if a != k}))

    def test_documents(self):
        def rd(p):
            with open(p, encoding='utf-8') as f:
                return f.read().split('\n')
        a, b = rd(F.README), rd(F.README_BEFORE)
        self.assertTrue(F.readme_ok(a, b))
        self.assertFalse(F.readme_ok(b, b))
        c = list(a); c[3] += 'x'
        self.assertFalse(F.readme_ok(c, b))
        c = list(a); c[45] += ' `--plan 1023`'
        self.assertFalse(F.readme_ok(c, b))
        rows = [l.split('\t') for l in rd('07_kernel/PROVENANCE.tsv') if l]
        md = rd('07_kernel/MODIFICATIONS.md')
        for u in F.UNITS:
            self.assertTrue(F.provenance_ok(rows, u, F.sha(F.OVL[u])) and F.modifications_ok(md, u))
            self.assertFalse(F.provenance_ok(rows, u, '0' * 64))
            self.assertFalse(F.provenance_ok(rows + [x for x in rows if x[0] == F.OVL[u]], u, F.sha(F.OVL[u])))
            self.assertFalse(F.modifications_ok([l for l in md if F.REL[u] not in l], u))
        self.assertTrue(F.texts_ok('01') and F.p05_ok())
        self.assertNotIn(F.COMMENT_FIX[0], F.body_of('async_fault'))

    def test_ledger(self):
        om = [a for u in F.UNITS for a, b, c in X.spec(u)['funcs']]
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, om, [], True), (624, {'OBJECT_MATCH': 559, 'CODE_BSS_INFERRED': 65}))
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, om, [], False), (None, None))


if __name__ == '__main__':
    unittest.main()
