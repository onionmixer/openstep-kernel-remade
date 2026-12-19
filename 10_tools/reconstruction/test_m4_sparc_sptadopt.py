#!/usr/bin/env python3
"""Tests of m4_sparc_sptadopt.py and pre1030_tree.py (plan 1030): each rule takes the real input and rejects changed ones.  Run from the repository root."""
import copy, json, os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import macho_obj
import m4_sparc_spt as X
import m4_sparc_sptadopt as F
import pre1030_tree as T

B, N = F.R + F.BASE_RUN + '/out/', F.R + F.RUN + '/out/'
KEY = 'L2_154__kern_exit.o'


def obj(p):
    d = F.rb(p)
    return macho_obj.parse(d), d


class Texts(unittest.TestCase):
    def test_pmap_ok(self):
        new, old = F.rt(F.src('01', 'pmap.h')), F.rt(os.path.join(X.BASE, F.PMAP))
        self.assertTrue(F.pmap_ok(new, old))
        self.assertFalse(F.pmap_ok(old, old))
        for a, b in (('pm_seg_va;', 'pm_seg_vb;'), ('struct context;\n', ''), ('    int\t\tpm_lock;\t/* 0x18 */\n', ''), (' * Copyright (c) 1999 Apple', ' * Copyright (c) 1998 Apple'),
                     ('\tRemoved ldt from pmap.', '\tRemoved.'), ('#import <kern/lock.h>\t/* (Darwin) */', '#import <kern/lock.h>'), ('#define PMAP_NULL', '#define PMAP_NUL')):
            self.assertEqual(new.count(a), 1, a)
            self.assertFalse(F.pmap_ok(new.replace(a, b), old), a)

    def test_text_ok(self):
        for u, part in (('pmap_srmmu', 'S'), ('simple_lock', 'H')):
            t, b = F.rt(F.src('01', u + '.c')), F.rt(X.part(F.P06, part))
            self.assertTrue(F.text_ok(u, t, b))
            self.assertFalse(F.text_ok(u, t + '\n', b))
            self.assertFalse(F.text_ok(u, t.replace('\n', '\r\n'), b))
            self.assertFalse(F.text_ok(u, '/* Copyright */\n' + t, b))
        t, b = F.rt(F.src('01', 'simple_lock.c')), F.rt(X.part(F.P06, 'H'))
        self.assertFalse(F.text_ok('simple_lock', t.replace(F.LOCK_CODE, 'int x;\n' + F.LOCK_CODE), b))         # code before the part

    def test_check_nn(self):
        self.assertEqual(F.check_nn('03'), '03')
        for x in ('0', '00', '04', 'n1', '001'):
            with self.assertRaises(AssertionError):
                F.check_nn(x)


class Objects(unittest.TestCase):
    def setUp(self):
        self.a, self.b = obj(B + F.BASE_PREFIX + KEY), obj(N + F.PREFIX + KEY)

    def test_same_code(self):
        self.assertNotEqual(self.a[1], self.b[1])
        self.assertEqual(F.same_code(self.b, self.a), (True, True))
        self.assertEqual((F.pmap_stab(self.a[0]), F.pmap_stab(self.b[0])), ('old', 'new'))

    def changed(self, f):
        o, d = copy.deepcopy(self.b[0]), bytearray(self.b[1])
        d = f(o, d) or d
        return F.same_code((o, bytes(d)), self.a)[0]

    def test_same_code_rejects(self):
        tx = [s for s in self.b[0]['sections'] if s['sectname'] == '__text'][0]
        ext = next(i for i, r in enumerate(tx['relocs']) if not r['scattered'] and r['extern'])
        sym = next(i for i, y in enumerate(self.b[0]['symbols']) if not y['stab'] and y['ext'])
        sect = lambda o: [s for s in o['sections'] if s['sectname'] == '__text'][0]

        def byte(o, d): d[tx['offset'] + 8] ^= 1
        def header(o, d): o['flags'] ^= 1
        def reloc_target(o, d): sect(o)['relocs'][ext]['symbolnum'] = sym if sect(o)['relocs'][ext]['symbolnum'] != sym else sym + 1
        def reloc_gone(o, d): sect(o)['relocs'].pop()
        def reloc_order(o, d): sect(o)['relocs'][:2] = sect(o)['relocs'][1::-1]
        def align(o, d): sect(o)['align'] += 1
        def value(o, d): o['symbols'][sym]['value'] += 4
        def name(o, d): o['symbols'][sym]['name'] += 'x'
        def extra(o, d): o['symbols'].append(dict(o['symbols'][sym]))
        for f in (byte, header, reloc_target, reloc_gone, reloc_order, align, value, name, extra):
            self.assertFalse(self.changed(f), f.__name__)
        def stab(o, d): next(y for y in o['symbols'] if y['stab'])['name'] += 'x'
        self.assertTrue(self.changed(stab))                                                             # debug symbols are not judged

    def test_serials(self):
        k = 'L2_268__mach_server.o'
        a = obj(B + F.BASE_PREFIX + k)
        i = next(i for i, y in enumerate(a[0]['symbols']) if not y['stab'] and not y['ext'] and y['name'].rsplit('.', 1)[-1].isdigit())
        o = copy.deepcopy(a[0])
        o['symbols'][i]['name'] = o['symbols'][i]['name'].rsplit('.', 1)[0] + '.9999'
        self.assertTrue(F.same_code((o, a[1]), a)[0])                                                    # only the number
        for f in (lambda y: y.update(name='_x.9999'), lambda y: y.update(value=y['value'] + 4), lambda y: y.update(ext=True, type=y['type'] | 1), lambda y: y.update(name=y['name'].rsplit('.', 1)[0])):
            q = copy.deepcopy(o)
            f(q['symbols'][i])
            self.assertFalse(F.same_code((q, a[1]), a)[0])
        self.assertGreater(F.code_view(*a)[1], 1)

    def test_same_as_p06(self):
        for u in F.UNITS:
            n, o = obj(N + F.OUTNAME[u]), obj(F.p06obj(u))
            self.assertEqual(F.same_as_p06(u, n[0], n[1], o[0], o[1]), (True, []))
        u = 'pmap_srmmu'
        n, o = obj(N + F.OUTNAME[u]), obj(F.p06obj(u))
        for nm, want in (('_master_cpu', (True, ['_master_cpu'])), ('_kernel_seg_tables_end', None)):
            q = copy.deepcopy(n[0])
            q['symbols'] = [y for y in q['symbols'] if y['name'] != nm]
            r = F.same_as_p06(u, q, n[1], o[0], o[1])
            self.assertEqual(r, want) if want else self.assertFalse(r[0])
        for nm, k, v in (('_kernel_pmap_store', 'value', 48), ('_lru_context', 'name', '_lru'), ('_set_pte', 'value', 0)):
            q = copy.deepcopy(n[0])
            next(y for y in q['symbols'] if y['name'] == nm and not y['stab'])[k] = v
            self.assertFalse(F.same_as_p06(u, q, n[1], o[0], o[1])[0], nm)


class Judge(unittest.TestCase):
    def rows(self):
        return [('r%d' % i, 'old', 'new', False, True) for i in range(F.N_READ)] + [('s%d' % i, None, None, True, True) for i in range(F.BASE_N[1] - F.N_READ)]

    def test_cohort(self):
        ok = lambda r, l=(): all(F.cohort_judge(r, list(l)).values())
        self.assertTrue(ok(self.rows()))
        self.assertFalse(ok(self.rows(), [3]))
        for i, x in ((0, ('r0', 'old', 'new', False, False)), (0, ('r0', 'old', 'old', True, True)), (0, ('r0', 'old', None, False, True)), (200, ('s62', None, None, False, True)),
                     (200, ('s62', None, 'new', False, True)), (0, ('r1', 'old', 'new', False, True))):
            r = self.rows()
            r[i] = x
            self.assertFalse(ok(r), x)
        self.assertFalse(ok(self.rows()[:-1]))

    def test_lines(self):
        r, e = F.lines_now()
        self.assertEqual((len(r), len(e), e[-2:]), (584, 293, ['EXPECT ' + F.OUTNAME[u] for u in F.UNITS]))
        base = open(F.BASE_CMD[0]).read()
        p = X.commands(F.P06)
        with self.assertRaises(AssertionError):
            F.lines_from(base.replace('EXPECT ' + F.BASE_LAST + '\n', ''), *p)
        with self.assertRaises(AssertionError):
            F.lines_from(base, [x.replace('simple_lock.c', 'other.c') for x in p[0]], p[1])

    def test_unit_accept(self):
        S = json.load(open(F.RECN))['summary']
        for u in F.UNITS:
            v = S['units'][u]
            self.assertTrue(F.unit_ok(v))
            for k, x in (('status', 'invalid'), ('equal_p06', False), ('stderr_empty', False), ('cmd_status', ['0', '1']), ('data', None), ('dep_ok', False)):
                self.assertFalse(F.unit_ok(dict(v, **{k: x})), k)
        good = {k: True for k in F.ACCEPT_KEYS}
        self.assertTrue(F.accept(good))
        for k in F.ACCEPT_KEYS:
            self.assertFalse(F.accept(dict(good, **{k: False})))
            self.assertFalse(F.accept({a: b for a, b in good.items() if a != k}))


class Documents(unittest.TestCase):
    def test_rows(self):
        F_ = {p: F.sha(p) for p in list(F.OVL.values()) + [F.PMAP_OVL]}
        rd = lambda p: open(p, encoding='utf-8').read().split('\n')
        rows = [l.split('\t') for l in rd(T.PROV) if l]
        self.assertTrue(F.provenance_ok(rows, F_))
        for p in F_:
            self.assertFalse(F.provenance_ok([x for x in rows if x[0] != p], F_))
            self.assertFalse(F.provenance_ok(rows, dict(F_, **{p: '0' * 64})))
            self.assertFalse(F.provenance_ok([x[:1] + ['nextmach'] + x[2:] if x[0] == p else x for x in rows], F_))
        md = rd(T.MODS)
        self.assertTrue(F.modifications_ok(md))
        self.assertFalse(F.modifications_ok([l for l in md if 'v183.34/sparc/' + F.PMAP not in l or F.REL['pmap_srmmu'] in l]))
        tab = json.load(open(T.TABLE, encoding='utf-8'))
        after = rd(T.README)
        before = '\n'.join(after).replace(tab['readme_sentence'], '').split('\n')
        self.assertTrue(F.readme_ok(after, before))
        self.assertFalse(F.readme_ok(before, before))
        self.assertFalse(F.readme_ok([l.replace('`--plan 1030`', '`--plan 1031`') for l in after], before))

    def test_restore(self):
        tab = json.load(open(T.TABLE, encoding='utf-8'))
        e, new = tab['files'][T.PMAP], F.rb(T.PMAP)
        self.assertEqual(T.restore_text(new, e), F.rb(os.path.join(X.BASE, F.PMAP)))
        with self.assertRaises(AssertionError):
            T.restore_text(new + b'\n', e)
        with self.assertRaises(AssertionError):
            T.restore_text(new, dict(e, hunks=e['hunks'][:-1]))
        pv = open(T.PROV, encoding='utf-8').read()
        r = T.restore_provenance(pv, tab['provenance'][T.PMAP], tab['added'])
        self.assertTrue(T.TAG not in r and r.count('\n') == pv.count('\n') - 2)
        with self.assertRaises(AssertionError):
            T.restore_provenance(pv, tab['provenance'][T.PMAP], tab['added'][:1])
        with self.assertRaises(AssertionError):
            T.restore_modifications(open(T.MODS, encoding='utf-8').read(), 2)
        with self.assertRaises(AssertionError):
            T.restore_readme('x', tab['readme_sentence'])


if __name__ == '__main__':
    unittest.main()
