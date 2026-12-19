#!/usr/bin/env python3
"""Tests of m4_sparc_pmadopt.py and pre1032_tree.py (plan 1032): each rule takes the real input and rejects changed ones.  Run from the repository root."""
import copy, json, os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import macho_obj
import m4_sparc_pmap as X
import m4_sparc_pmadopt as F
import pre1032_tree as T

RUN = F.R + F.prid(F.ADOPT_NN) + '/out/'


def obj(p):
    d = F.rb(p)
    return macho_obj.parse(d), d


class Texts(unittest.TestCase):
    def test_pmap_text(self):
        t, head, dw = F.rt(F.src('01', F.NEW)), F.rt(X.part('04', X.HEAD)), F.rt(F.DARWIN[0])
        B = F.rt(X.part('04', 'P')) + F.rt(X.part('04', 'X'))
        ok = lambda x: F.pmap_text_ok(x, head, B, dw)
        self.assertTrue(ok(t))
        for a, b in ((' * Copyright (c) 1999 Apple Computer, Inc. All rights reserved.', ' * Copyright (c) 1998 Apple Computer, Inc. All rights reserved.'), ('NeXT Computer, Inc.\n *\n * Intel386', 'NeXT Computer.\n *\n * Intel386'),
                     ('/* Modified 2026-12-19: see 07_kernel/MODIFICATIONS.md */\n\n', ''), ('pmap_clear_modify() and', 'pmap_clear_modified() and'),
                     ('\npmap_extract(pmap, va)\n', '\npmap_extract(pmap, vb)\n'), ('extern int\t\tvac;\n', ''), ('#import <kern/zalloc.h>\n', '#import <kern/zalloc.h>\nint x;\n'),
                     ('extern int\t\tvac;\n', 'extern int\t\tvac;\nstruct pgdesc;\n')):
            self.assertEqual(t.count(a), 1, a)
            self.assertFalse(ok(t.replace(a, b)), a)
        for x in (t + '\n', t.replace('\n', '\r\n'), F.notices(dw)[0] + '\n' + t, '\n' + t):
            self.assertFalse(ok(x))
        self.assertEqual([n.split('\n')[1][:24] for n in F.notices(dw)], [' * Copyright (c) 1999 Ap', ' * Copyright (c) 1992 Ne'])

    def test_srmmu_text(self):
        t, old, by = F.rt(F.src('01', F.OLD)), F.rt(os.path.join(X.BASE, F.OLD)), F.rt(F.BYVAL[0])
        self.assertTrue(F.srmmu_text_ok(t, old, by))
        self.assertFalse(F.srmmu_text_ok(old, old, by))
        self.assertFalse(F.srmmu_text_ok(t, t, by))
        self.assertFalse(F.srmmu_text_ok(t.replace('\tentry.desc->sd_valid--;\n', '', 1), old, by))
        a = '\ngarbage_collect(g)\n'                                                              # a change outside the four functions, in both texts
        self.assertEqual((t.count(a), by.count(a)), (1, 1))
        self.assertFalse(F.srmmu_text_ok(t.replace(a, a.replace('collect', 'collector')), old, by.replace(a, a.replace('collect', 'collector'))))

    def test_check_nn(self):
        self.assertEqual(F.check_nn('03'), '03')
        for x in ('0', '00', '04', 'n1', '001'):
            with self.assertRaises(AssertionError):
                F.check_nn(x)


class Objects(unittest.TestCase):
    def test_same_as_p04(self):
        n, o = obj(RUN + F.OUTNAME), obj(F.P04OBJ)
        self.assertEqual(F.same_as_p04(n[0], n[1], o[0], o[1]), (True, True))
        for nm, k, v in (('_pmap_info', 'value', 260), ('_garbage', 'name', '_garbag'), ('_pmap_extract', 'value', 0), ('_level3_only', 'ext', False)):
            q = copy.deepcopy(n[0])
            y = next(y for y in q['symbols'] if y['name'] == nm and not y['stab'])
            y[k] = v
            if k == 'ext':
                y['type'] &= ~1
            self.assertFalse(F.same_as_p04(q, n[1], o[0], o[1])[0], nm)
        for f in (lambda q, d: q['symbols'].remove(next(y for y in q['symbols'] if y['name'] == '_master_cpu' and not y['stab'])),
                  lambda q, d: d.__setitem__(q['sections'][0]['offset'] + 8, d[q['sections'][0]['offset'] + 8] ^ 1), lambda q, d: q['sections'][0]['relocs'].pop()):
            q, d = copy.deepcopy(n[0]), bytearray(n[1])
            f(q, d)
            self.assertFalse(F.same_as_p04(q, bytes(d), o[0], o[1])[0])

    def test_unit_accept(self):
        S = json.load(open(F.RECN))['summary']
        for u in ('pmap', 'pmap_srmmu'):
            v = S['units'][u]
            self.assertTrue(F.unit_ok(v))
            for k, x in (('status', 'invalid'), ('same_as_probe', False), ('stderr_empty', False), ('cmd_status', ['0', '1']), ('data', None), ('dep_ok', False), ('supported', False)):
                self.assertFalse(F.unit_ok(dict(v, **{k: x})), k)
        self.assertEqual([len(S['units'][u]['names']) for u in S['units']], [58, 20])
        good = {k: True for k in F.ACCEPT_KEYS}
        self.assertTrue(F.accept(good))
        for k in F.ACCEPT_KEYS:
            self.assertFalse(F.accept(dict(good, **{k: False})))
            self.assertFalse(F.accept({a: b for a, b in good.items() if a != k}))

    def test_dep(self):
        st = F.pstage('01')
        k = next(i for i, l in enumerate(F.lines_now()[0]) if l.endswith(' -M src/' + F.NEW))
        t = F.VA.log(RUN + '_log', k)[1].decode('latin1')
        self.assertTrue(F.dep_ok_text(t, F.NEW, st)[0])
        for x in (t.replace('pmap.o:', 'pmap_pool.o:', 1), t + ' src/src/vm/none.h', t + ' /usr/include/x.h', ''):
            self.assertFalse(F.dep_ok_text(x, F.NEW, st)[0])
        self.assertFalse(F.dep_ok_text(t, F.OLD, st)[0])


class Judge(unittest.TestCase):
    def rows(self):
        return [(F.SRMMU_KEY, False, True, True)] + [('s%d' % i, True, True, True) for i in range(F.BASE_N[1] - 1)]

    def test_cohort(self):
        ok = lambda r, l=(): all(F.cohort_judge(r, list(l)).values())
        self.assertTrue(ok(self.rows()))
        self.assertFalse(ok(self.rows(), [3]))
        for i, x in ((0, (F.SRMMU_KEY, False, False, True)), (0, (F.SRMMU_KEY, False, True, False)), (0, ('other', True, True, True)), (9, ('s8', False, True, True)), (9, ('s7', True, True, True))):
            r = self.rows()
            r[i] = x
            self.assertFalse(ok(r), x)
        self.assertFalse(ok(self.rows()[:-1]))

    def test_lines(self):
        r, e = F.lines_now()
        self.assertEqual((len(r), len(e), e[-1]), (586, 294, 'EXPECT ' + F.OUTNAME))
        base, p = open(F.BASE_CMD[0]).read(), X.commands(F.P04)
        for a in ((base.replace('EXPECT ' + F.BASE_LAST + '\n', ''), p[0], p[1]), (base, [x.replace('pmap_whole.c', 'other.c') for x in p[0]], p[1]), (base, p[0], p[1][:-1]),
                  (base, p[0][:-1] + [p[0][-1].replace(' -O2 ', ' -O1 ')], p[1])):
            with self.assertRaises(AssertionError):
                F.lines_from(*a)


class Documents(unittest.TestCase):
    def test_rows(self):
        F_ = {p: F.sha(p) for p in F.OVL.values()}
        rd = lambda p: open(p, encoding='utf-8').read().split('\n')
        rows = [l.split('\t') for l in rd(T.PROV) if l]
        self.assertTrue(F.provenance_ok(rows, F_))
        for p in F_:
            self.assertFalse(F.provenance_ok([x for x in rows if x[0] != p], F_))
            self.assertFalse(F.provenance_ok(rows, dict(F_, **{p: '0' * 64})))
            self.assertFalse(F.provenance_ok([x[:1] + ['nextmach'] + x[2:] if x[0] == p else x for x in rows], F_))
        self.assertFalse(F.provenance_ok([x[:4] + ['authored'] + x[5:] if x[0] == T.ADDED else x for x in rows], F_))                # no licence named
        md = rd(T.MODS)
        self.assertTrue(F.modifications_ok(md))
        self.assertFalse(F.modifications_ok([l for l in md if F.TAG not in l or F.OLD in l]))
        tab = json.load(open(T.TABLE, encoding='utf-8'))
        after = rd(T.README)
        before = '\n'.join(after).replace(tab['readme_sentence'], '').split('\n')
        self.assertTrue(F.readme_ok(after, before))
        self.assertFalse(F.readme_ok(before, before))
        self.assertFalse(F.readme_ok([l.replace('`--plan 1032`', '`--plan 1033`') for l in after], before))

    def test_restore(self):
        tab = json.load(open(T.TABLE, encoding='utf-8'))
        e, new = tab['files'][T.SRMMU], F.rb(T.SRMMU)
        self.assertEqual(T.restore_text(new, e), F.rb(os.path.join(X.BASE, F.OLD)))
        for x, y in ((new + b'\n', e), (new, dict(e, hunks=e['hunks'][:-1]))):
            with self.assertRaises(AssertionError):
                T.restore_text(x, y)
        rd = lambda p: open(p, encoding='utf-8', newline='').read()
        pv, old = rd(T.PROV), tab['provenance'][T.SRMMU]
        got = {T.PROV: T.restore_provenance(pv, old), T.MODS: T.restore_modifications(rd(T.MODS)), T.README: T.restore_readme(rd(T.README), tab['readme_sentence'])}
        self.assertEqual({p: T.shab(t.encode('utf-8')) for p, t in got.items()}, tab['documents'])
        for f in (lambda: T.restore_provenance(got[T.PROV], old), lambda: T.restore_modifications(got[T.MODS]), lambda: T.restore_readme(got[T.README], tab['readme_sentence']),
                  lambda: T.restore_provenance(pv + 'x\t' + T.TAG + '\n', old)):
            with self.assertRaises(AssertionError):
                f()


if __name__ == '__main__':
    unittest.main()
