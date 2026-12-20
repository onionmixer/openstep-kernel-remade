#!/usr/bin/env python3
"""tests of m4_sparc_fpadopt.py and pre1041_tree.py (plan 1041): texts and notice, the two probe modules, the p02 comparison and its rejections, sections, symbol table,
__bss set, command lines, unit rule, document rows, ledger, restore."""
import os, sys, copy, json, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import macho_obj
import m4_sparc_fpadopt as F
import pre1041_tree as T

MA, FS = F.UNITS


def load(u):
    d = F.rb(F.p02obj(u))
    return macho_obj.parse(d), d


class Texts(unittest.TestCase):
    def test_texts(self):
        for u in F.UNITS:
            t, b = F.rt(F.src('01', u)), F.parts(u)
            self.assertTrue(F.text_right(u, t, b) and F.texts_ok('01'))
            self.assertFalse(F.text_right(FS if u == MA else MA, t, b))
            both = [t[1:], t.replace('\n', '\r\n'), t + '\n', t.replace('are provisional', 'are probe'), t.replace('are provisional', 'are final'), t.replace(' * %s.c -- ' % u, ' * Copyright\n * %s.c -- ' % u),
                    t.replace('OPENSTEP', 'OPENST\xc9P', 1), t.replace('\n */\n\n#import', '\n */\n\n/* x */\n#import')]
            own = {MA: [t.replace('/* \n', '/*\n', 1), t.replace('mwyoung', 'x', 1), t.replace('Carnegie', 'C.', 1), t.replace('Modified 2026-12-20', 'Modified 2026-12-19'), t.replace('VM_OBJECT_NULL', 'kernel_object', 1),
                        t.replace('has the steps of', 'x'), t.replace('through the insertion of kernel_object', 'x'), t.replace('VM_MIN_KERNEL_ADDRESS', '0')],
                   FS: [t.replace('#define\tFSI_FAULT\t6', '#define\tFSI_FAULT\t7'), t.replace('div.c 1.11', 'div.c 1.12'), t.replace('while (i--)', 'while (--i)', 1), t.replace('>> 21) & 7) == 6', '>> 22) & 7) == 6'),
                        t.replace('(unsigned)win > 0xf0000000', '(unsigned)win >= 0xf0000000'), t.replace('fs_addr there is fs_w7 here', 'x'), t.replace('One file is a choice', 'One file'), t.replace('no symbol in', 'no name in')]}[u]
            for i, x in enumerate(both + own):
                self.assertNotEqual(x, t, (u, i))
                self.assertFalse(F.text_right(u, x, b), (u, i))

    def test_modules(self):
        self.assertTrue(F.modules_ok() and F.p02_ok())
        self.assertEqual([F.MOD[u].__name__ for u in F.UNITS], ['m4_sparc_fpum', 'm4_sparc_fpar'])
        for k, v in (('BASE', 'x'), ('BASE_SHA', 'x'), ('FP_BASE', 'x')):
            keep = getattr(F.XA, k)
            setattr(F.XA, k, v)
            try:
                self.assertFalse(F.modules_ok(), k)
            finally:
                setattr(F.XA, k, keep)
        for u in F.UNITS:
            keep = F.PROBE[u]
            for bad in ((keep[0] + 5, keep[1], keep[2]), (keep[0], (keep[1][0], '0' * 8), keep[2])):
                F.PROBE[u] = bad
                try:
                    self.assertFalse(F.p02_ok())
                finally:
                    F.PROBE[u] = keep


class Objects(unittest.TestCase):
    def test_same_as_p02(self):
        for u in F.UNITS:
            self.one(u)

    def one(self, u):
        ob, d = load(u)
        self.assertEqual(F.same_as_p02(ob, d, ob, d), (True, True))

        def bad(change, nd=d):
            m = copy.deepcopy(ob)
            change(m)
            self.assertFalse(F.same_as_p02(m, nd, ob, d)[0])
        first = lambda m, k: next(y for y in m['symbols'] if y['kind'] == k and not y['stab'])
        local = lambda m: next(y for y in m['symbols'] if y['name'] == '_fsi_round' and not y['stab'])
        sect = lambda m, n: next(s for s in m['sections'] if s['sectname'] == n)
        bad(lambda m: first(m, 'SECT').update(value=first(m, 'SECT')['value'] + 4))
        bad(lambda m: first(m, 'SECT').update(name='_other'))
        bad(lambda m: first(m, 'SECT').update(desc=1))
        bad(lambda m: first(m, 'UNDF').update(name='_other'))
        if u == FS:
            bad(lambda m: local(m).update(name='_fsi_round2'))
            bad(lambda m: local(m).update(ext=True, type=0xf))
            m = copy.deepcopy(ob)                                              # another symbol order: seen, and not accepted by unit_ok
            k = [i for i, y in enumerate(m['symbols']) if y['kind'] == 'UNDF' and not y['stab']]
            m['symbols'][k[0]], m['symbols'][k[1]] = m['symbols'][k[1]], m['symbols'][k[0]]
            self.assertEqual(F.same_as_p02(m, d, ob, d)[1], False)
        bad(lambda m: m.update(flags=m['flags'] ^ 1))
        bad(lambda m: m['symbols'].append(dict(first(m, 'SECT'), index=9999)))
        for n in F.SECTS[u]:
            x = bytearray(d)
            x[sect(ob, n)['offset'] + sect(ob, n)['size'] - 3] ^= 1
            bad(lambda m: None, bytes(x))
            if n == '__data':
                continue
            bad(lambda m: sect(m, n)['relocs'][0].update(address=sect(m, n)['relocs'][0]['address'] + 4))
            bad(lambda m: sect(m, n)['relocs'].reverse())

    def test_shape(self):
        for u in F.UNITS:
            ob, d = load(u)
            self.assertTrue(F.shape_right(u, ob))
            self.assertFalse(F.shape_right(FS if u == MA else MA, ob))

            def bad(change):
                m = copy.deepcopy(ob)
                change(m)
                self.assertFalse(F.shape_right(u, m))
            bad(lambda m: m['sections'].append(dict(m['sections'][0], sectname='__bss')))
            bad(lambda m: m['sections'].append(dict(m['sections'][-1])))                  # the same section twice
            bad(lambda m: m['sections'].pop())
            bad(lambda m: m['sections'][-1].update(size=0))
            bad(lambda m: next(y for y in m['symbols'] if y['kind'] == 'UNDF' and not y['stab']).update(kind='COMMON', value=4))

    def test_symbols(self):
        y = lambda n, k, ext=True, stab=False: dict(name=n, kind=k, ext=ext, stab=stab)
        ob = lambda *a: dict(symbols=[y(*x) for x in a])
        old = [('a', ob(('_fp_emulator', 'UNDF'), ('_fpu_simulator', 'UNDF'), ('_map_alloc', 'UNDF'), ('_x', 'SECT'), ('_z', 'ABS'))), ('b', ob(('_c', 'COMMON'), ('_new', 'SECT', False), ('_new', 'SECT', True, True)))]
        new = [('m', ob(('_map_alloc', 'SECT'), ('_x', 'UNDF'), ('_c', 'UNDF'))), ('f', ob(('_fp_emulator', 'SECT'), ('_fpu_simulator', 'SECT'), ('_new', 'SECT'), ('_z', 'UNDF')))]
        names, und = ['_map_alloc', '_fp_emulator', '_fpu_simulator', '_new'], ['_x', '_c', '_z']
        R = lambda o=old, n=new, a=names, u=und: F.symbols_right(o, n, a, u)
        self.assertEqual((R()['ok'], R()['common'], R()['resolved']), (True, ['_c'], F.RESOLVED))
        for k in (dict(o=old + [('c', ob(('_new', 'SECT')))]), dict(o=old + [('c', ob(('_new', 'ABS')))]), dict(o=old + [('c', ob(('_new', 'COMMON')))]), dict(o=old + [('c', ob(('_new', 'UNDF')))]), dict(o=old[:1]), dict(o=old[1:]),
                  dict(n=new[:1]), dict(n=new + [('g', ob(('_new', 'SECT')))]), dict(n=new + [('g', ob(('_w', 'COMMON')))]), dict(a=names[1:]), dict(a=names + ['_w']), dict(u=und[1:]), dict(u=und + ['_w'])):
            self.assertFalse(R(**k)['ok'], k)
        self.assertRaises(AssertionError, R, o=[('q', ob(('_q', 'OTHER')))])
        named = [x for u in F.UNITS for x, a, b in F.MOD[u].spec(u)['funcs'] if x not in F.MOD[u].spec(u)['local_text']]
        self.assertEqual(sorted(named), sorted(F.symbol_tables([(u, load(u)[0]) for u in F.UNITS])[0]))

    def test_bss_set(self):
        a = ['S%d' % i for i in range(F.N_BSS)]
        self.assertTrue(F.bss_set_right(a, list(a)))
        for x, y in ((a, a[1:]), (a, a + ['x']), (a, a[1:] + ['x']), (a[1:], a[1:]), (a[1:] + [a[1]], a[1:] + [a[1]])):
            self.assertFalse(F.bss_set_right(x, y))


class Rules(unittest.TestCase):
    def test_lines(self):
        r, e = F.probe_lines('01')
        self.assertEqual((len(r), len(e)), (4, 2))
        c = {u: F.MOD[u].commands('02') for u in F.UNITS}
        for a, b in zip(r, c[MA][0][:2] + c[FS][0][2:]):
            self.assertEqual(len(a.split()), len(b.split()))
            self.assertEqual(sum(x != y for x, y in zip(a.split(), b.split())), 1 if '-o' in a.split() else 0)
        self.assertRaises((AssertionError, ValueError), F.probe_lines_from, {MA: c[FS], FS: c[MA]}, '01')
        self.assertRaises((AssertionError, ValueError), F.probe_lines_from, {MA: (c[MA][0][1:], c[MA][1]), FS: c[FS]}, '01')
        L, E = F.lines_now()
        self.assertEqual((len(L), len(E), E[-3:]), (596, 299, ['EXPECT V1041__S4_065__autoconf.o', 'EXPECT V1041__S4_066__map_alloc.o', 'EXPECT V1041__S4_067__fpu_sim.o']))
        b = F.rt(F.BASE_CMD[0])
        for a in ((b.replace('EXPECT ' + F.BASE_LAST, 'EXPECT x.o'), r, e, '01'), (b, r[2:] + r[:2], e, '01'), (b, r[:3], e, '01'), (b, r, e, '02'), (b, r, e[::-1], '01'), (b, r, [], '01')):
            self.assertRaises((AssertionError, IndexError), F.adopt_lines, *a)
        for n in ('04', '00', '1'):
            self.assertRaises(AssertionError, F.check_nn, n)

    def test_unit_ok(self):
        u = dict(same_as_p02=True, symbol_order_same=True, shape_exact=True, stderr_empty=True, dep_ok=True, cmd_status=['0', '0'], data=dict(ok=True), status='supported', supported=True)
        self.assertTrue(F.unit_ok(u))
        for k, v in (('same_as_p02', False), ('symbol_order_same', False), ('shape_exact', False), ('stderr_empty', False), ('dep_ok', False), ('cmd_status', ['0', '1']), ('data', dict(ok=False)), ('data', None),
                     ('status', 'gate'), ('supported', False)):
            self.assertFalse(F.unit_ok(dict(u, **{k: v})), k)
            self.assertFalse(F.unit_ok({a: b for a, b in u.items() if a != k}), k)
        S = {k: True for k in F.ACCEPT_KEYS}
        self.assertTrue(F.accept(S))
        for k in F.ACCEPT_KEYS:
            self.assertFalse(F.accept(dict(S, **{k: False})) or F.accept({a: b for a, b in S.items() if a != k}))

    def test_ledger(self):
        sp = {u: F.MOD[u].spec(u) for u in F.UNITS}
        nm = [a for s in sp.values() for a, b, c in s['funcs'] if a not in s['local_text']]
        self.assertEqual((len(nm), sum(len(s['local_text']) for s in sp.values())), (30, 13))
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, nm, [], True), (865, {'OBJECT_MATCH': 729, 'CODE_BSS_INFERRED': 136}))
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, nm, [], False), (None, None))


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


class Documents(unittest.TestCase):
    def test_rows(self):
        h = {u: F.sha(F.OVL[u]) for u in F.UNITS}
        rows, md = [l.split('\t') for l in rd(T.PROV).split('\n') if l], rd(T.MODS).split('\n')
        self.assertTrue(F.provenance_ok(rows, h) and F.modifications_ok(md))
        for u in F.UNITS:
            p = F.OVL[u]
            mine = [x for x in rows if x[0] == p]
            self.assertFalse(F.provenance_ok([x for x in rows if x[0] != p], h) or F.provenance_ok(rows + mine, h) or F.provenance_ok(rows, dict(h, **{u: '0' * 64})))
            self.assertFalse(F.provenance_ok([['other'] + mine[0][1:]] + rows, h))                  # the tag in another row
            for i in (1, 2, 3, 5, 6) + ((4,) if u == MA else ()):
                self.assertFalse(F.provenance_ok([x[:i] + ['?'] + x[i + 1:] if x[0] == p else x for x in rows], h), (u, i))
            one = [l for l in md if F.TAG in l and '`v183.34/sparc/%s`' % F.REL[u] in l]
            self.assertEqual(len(one), 1)
            self.assertFalse(F.modifications_ok([l for l in md if l not in one]) or F.modifications_ok(md + one))
        self.assertFalse(F.modifications_ok([l.replace(F.COMMIT, 'x') if F.TAG in l else l for l in md]))

    def test_readme(self):
        a, b = rd(F.README).split('\n'), rd(F.README_BEFORE).split('\n')
        self.assertTrue(F.readme_ok(a, b))
        self.assertFalse(F.readme_ok(b, b))
        for k, x in ((3, 'x'), (45, ' `--plan 1037`'), (45, ' `--plan 1041`')):
            c = list(a)
            c[k] += x
            self.assertFalse(F.readme_ok(c, b))

    def test_restore(self):
        tab = json.loads(rd(T.TABLE))
        p, m, r = rd(T.PROV), rd(T.MODS), rd(T.README)
        s = lambda t: T.shab(t.encode('utf-8'))
        self.assertEqual({T.PROV: s(T.restore_provenance(p)), T.MODS: s(T.restore_modifications(m)), T.README: s(T.restore_readme(r, tab['readme_sentence']))}, tab['documents'])
        first = p.split('\n')[1]
        for x in (T.restore_provenance(p), p + first + ' ' + T.TAG + '\n'):                          # nothing to take out; the tag in another row
            self.assertRaises(AssertionError, T.restore_provenance, x)
        self.assertRaises(AssertionError, T.restore_modifications, T.restore_modifications(m))
        self.assertRaises(AssertionError, T.restore_modifications, m + '| x | ' + T.TAG + ' |\n')
        self.assertRaises(AssertionError, T.restore_readme, r + tab['readme_sentence'], tab['readme_sentence'])
        self.assertEqual(sorted(F.OVL.values()), T.ADDED)


if __name__ == '__main__':
    unittest.main()
