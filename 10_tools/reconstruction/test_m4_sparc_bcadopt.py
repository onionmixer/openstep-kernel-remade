#!/usr/bin/env python3
"""tests of m4_sparc_bcadopt.py and pre1044_tree.py (plan 1044): texts, the units of the probe, the p02 comparison and its rejections, sections and COMMON
symbols, pointer words, symbol table, __bss set, command lines, unit rule, document rows, ledger, restore."""
import os, sys, copy, json, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import macho_obj
import m4_sparc_bcadopt as F
import pre1044_tree as T

BC, FB, EV = F.UNITS


def load(u):
    d = F.rb(F.p02obj(u))
    return macho_obj.parse(d), d


class Texts(unittest.TestCase):
    def test_texts(self):
        for u in F.UNITS:
            t, b = F.rt(F.src('01', u)), F.parts(u)
            self.assertTrue(F.text_right(u, t, b) and F.texts_ok('01'))
            for v in F.UNITS:
                self.assertEqual(F.text_right(v, t, b), u == v)
            both = [t[1:], t.replace('\n', '\r\n'), t + '\n', t.replace('are provisional', 'are probe'), t.replace('are provisional', 'are final'), t.replace(' * %s.c -- ' % u, ' * Copyright\n * %s.c -- ' % u),
                    t.replace('OPENSTEP', 'OPENST\xc9P', 1), t.replace('\n */\n\n#import', '\n */\n\n/* x */\n#import'), t.replace('judgement: D017', 'x')]
            own = {BC: [t.replace('That they are here is a choice', 'x'), t.replace("c >= 'A'", "c > 'A'"), t.replace('0xfeffe000)', '0xfeffe001)'), t.replace('kd_atoi() of Mach4', 'x')],
                   FB: [t.replace('nearly the\n * same as Darwin 0.1', 'x'), t.replace('COLOR_LTGRAY\t0x00999999', 'COLOR_LTGRAY\t0x00999998'), t.replace('in the foreground color', 'x')],
                   EV: [t.replace('nearly the\n * same as Darwin 0.1', 'x'), t.replace('"EventSrcPCPointer"', '"EventSrcPCPointe"'), t.replace('does not give back', 'gives back')]}[u]
            for i, x in enumerate(both + own):
                self.assertNotEqual(x, t, (u, i))
                self.assertFalse(F.text_right(u, x, b), (u, i))

    def test_units(self):
        self.assertTrue(F.p02_ok())
        self.assertEqual([(F.PU[u], len(F.spec(u)['funcs']), F.p02obj(u).split('/')[-1]) for u in F.UNITS],
                         [('BasicConsoleJ', 12, 'P1043p02__J__BasicConsoleJ.o'), ('FBConsole', 23, 'P1043p02__F__FBConsole.o'), ('ev', 4, 'P1043p02__E__ev.o')])
        keep, pu = F.REC1043, dict(F.PU)
        F.REC1043 = (keep[0], '0' * 8)
        try:
            self.assertFalse(F.p02_ok())
        finally:
            F.REC1043 = keep
        F.PU[BC] = 'BasicConsole'                                                                # the probe's other unit with the file's name
        try:
            self.assertFalse(F.p02_ok())
        finally:
            F.PU.update(pu)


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
        local = lambda m: next(y for y in m['symbols'] if y['name'] == '_Fill' and not y['stab'])
        sect = lambda m, n: next(s for s in m['sections'] if s['sectname'] == n)
        bad(lambda m: first(m, 'SECT').update(value=first(m, 'SECT')['value'] + 4))
        bad(lambda m: first(m, 'SECT').update(name='_other'))
        bad(lambda m: first(m, 'SECT').update(desc=1))
        bad(lambda m: first(m, 'UNDF').update(name='_other'))
        if u == FB:
            bad(lambda m: local(m).update(name='_Fill2'))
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
            for v in F.UNITS:
                self.assertEqual(F.shape_right(v, ob), u == v, (u, v))

            def bad(change):
                m = copy.deepcopy(ob)
                change(m)
                self.assertFalse(F.shape_right(u, m))
            bad(lambda m: m['sections'].append(dict(m['sections'][0], sectname='__bss')))
            bad(lambda m: m['sections'].append(dict(m['sections'][-1])))                  # the same section twice
            bad(lambda m: m['sections'].pop())
            bad(lambda m: m['sections'][-1].update(size=0))
            bad(lambda m: next(y for y in m['symbols'] if y['kind'] == 'UNDF' and not y['stab']).update(kind='COMMON', value=4))
            if u == EV:
                k = next(i for i, y in enumerate(ob['symbols']) if y['kind'] == 'COMMON' and not y['stab'])
                bad(lambda m: m['symbols'][k].update(value=4))
                bad(lambda m: m['symbols'][k].update(name='_x'))
                bad(lambda m: m['symbols'][k].update(ext=False))
                bad(lambda m: m['symbols'].pop(k))
                bad(lambda m: next(r for r in m['sections'][0]['relocs'] if r.get('extern')).update(symbolnum=k))      # something refers to it

    def test_pointer_words(self):
        ob, d = load(EV)
        self.assertTrue(F.X.pointer_fields_ok(ob, d, F.PU[EV]))
        s = next(x for x in ob['sections'] if x['sectname'] == '__data')
        for o in (3, 7):
            x = bytearray(d)
            x[s['offset'] + o] ^= 4
            self.assertFalse(F.X.pointer_fields_ok(ob, bytes(x), F.PU[EV]))

    def test_dep_inside(self):
        self.assertTrue(F.dep_inside('ev.o: src/a.c \\\n src/b/../c.h\n'))
        for x in ('ev.o: src/a.c src/../07/c.h', 'ev.o: /usr/include/x.h', 'ev.o: src/b/../../src2/c.h'):
            self.assertFalse(F.dep_inside(x), x)

    def test_symbols(self):
        y = lambda n, k, v=0, ext=True, stab=False: dict(name=n, kind=k, ext=ext, stab=stab, value=v)
        ob = lambda *a: dict(symbols=[y(*x) for x in a])
        com = [(n, 'COMMON', 4) for n in F.ONLY_COMMON]
        old = [('a', ob(('_x', 'SECT'), ('_z', 'ABS'), ('_mc', 'COMMON', 8))), ('b', ob(*com + [('_new', 'SECT', 0, False), ('_new', 'SECT', 0, True, True), ('_mc', 'COMMON', 8)]))]
        new = [('m', ob(('_new', 'SECT'), ('_x', 'UNDF'), *[(n, 'UNDF') for n in F.ONLY_COMMON])), ('f', ob(('_two', 'SECT'), ('_z', 'UNDF'), ('_mc', 'COMMON', 8), *[(n, 'UNDF') for n in F.OPEN]))]
        names, und, cs = ['_new', '_two'], ['_x', '_z'] + F.ONLY_COMMON + F.OPEN, [('_mc', 'f', 8)]
        R = lambda o=old, n=new, a=names, u=und, c=cs: F.symbols_right(o, n, a, u, c)
        self.assertEqual((R()['ok'], R()['common'], R()['open'], R()['resolved']), (True, F.ONLY_COMMON, F.OPEN, []))
        for k in (dict(o=old + [('c', ob(('_new', 'SECT')))]), dict(o=old + [('c', ob(('_new', 'ABS')))]), dict(o=old + [('c', ob(('_new', 'COMMON', 4)))]), dict(o=old + [('c', ob(('_new', 'UNDF')))]), dict(o=old[:1]), dict(o=old[1:]),
                  dict(o=old + [('c', ob(('_mc', 'SECT')))]), dict(o=old + [('c', ob(('_mc', 'COMMON', 4)))]), dict(o=old + [('c', ob((F.OPEN[0], 'SECT')))]), dict(o=old + [('c', ob((F.ONLY_COMMON[0], 'SECT')))]),
                  dict(n=new[:1]), dict(n=new + [('g', ob(('_new', 'SECT')))]), dict(n=new + [('g', ob(('_w', 'COMMON', 4)))]), dict(n=new + [('g', ob(('_mc', 'COMMON', 8)))]), dict(a=names[1:]), dict(a=names + ['_w']), dict(u=und[1:]),
                  dict(u=und + ['_w']), dict(c=[]), dict(c=[('_mc', 'f', 4)]), dict(c=[('_mc', 'm', 8)])):
            self.assertFalse(R(**k)['ok'], k)
        self.assertRaises(AssertionError, R, o=[('q', ob(('_q', 'OTHER')))])
        named = [x for u in F.UNITS for x, a, b in F.spec(u)['funcs'] if x not in F.spec(u)['local_text']] + F.DATA_NAMES
        D, C, N = F.symbol_tables([(u, load(u)[0]) for u in F.UNITS])
        self.assertEqual((sorted(named), dict(C)), (sorted(D), {'_master_cpu': [(EV, 8)]}))
        self.assertEqual(len(F.OPEN), 11)

    def test_bss_set(self):
        a = ['S%d' % i for i in range(F.N_BSS)]
        self.assertTrue(F.bss_set_right(a, list(a)))
        for x, y in ((a, a[1:]), (a, a + ['x']), (a, a[1:] + ['x']), (a[1:], a[1:]), (a[1:] + [a[1]], a[1:] + [a[1]])):
            self.assertFalse(F.bss_set_right(x, y))


class Rules(unittest.TestCase):
    def test_lines(self):
        r, e = F.probe_lines('01')
        self.assertEqual((len(r), len(e)), (6, 3))
        c, x = F.X.commands('02')
        for j, k in enumerate((0, 1, 6, 7, 8, 9)):
            a, b = r[j].split(), c[k].split()
            self.assertEqual(len(a), len(b))
            self.assertEqual(sum(p != q for p, q in zip(a, b)), (j < 2) + ('-o' in a))
        for a in ((c[2:] + c[:2], x, '01'), (c[1:], x, '01'), (c, x[::-1], '01'), (c, x[1:], '01'), (c[:2], x[:1], '01')):
            self.assertRaises((AssertionError, ValueError), F.probe_lines_from, *a)
        L, E = F.lines_now()
        self.assertEqual((len(L), len(E), E[-4:]), (602, 302, ['EXPECT V1044__S4_067__fpu_sim.o', 'EXPECT V1044__S4_068__BasicConsole.o', 'EXPECT V1044__S4_069__FBConsole.o', 'EXPECT V1044__S4_070__ev.o']))
        b = F.rt(F.BASE_CMD[0])
        for a in ((b.replace('EXPECT ' + F.BASE_LAST, 'EXPECT x.o'), r, e, '01'), (b, r[2:] + r[:2], e, '01'), (b, r[:5], e, '01'), (b, r, e, '02'), (b, r, e[::-1], '01'), (b, r, [], '01')):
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
        sp = {u: F.spec(u) for u in F.UNITS}
        nm = [a for s in sp.values() for a, b, c in s['funcs'] if a not in s['local_text']]
        self.assertEqual((len(nm), sum(len(s['local_text']) for s in sp.values())), (6, 33))
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, nm, [], True), (871, {'OBJECT_MATCH': 735, 'CODE_BSS_INFERRED': 136}))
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
            for i in (1, 2, 3, 4, 5, 6):
                self.assertFalse(F.provenance_ok([x[:i] + ['?'] + x[i + 1:] if x[0] == p else x for x in rows], h), (u, i))
            one = [l for l in md if F.TAG in l and '`v183.34/sparc/%s`' % F.REL[u] in l]
            self.assertEqual(len(one), 1)
            self.assertFalse(F.modifications_ok([l for l in md if l not in one]) or F.modifications_ok(md + one))
        for x in ('kd_atoi', 'nearly the same'):
            self.assertFalse(F.modifications_ok([l.replace(x, 'x') if F.TAG in l else l for l in md]))

    def test_readme(self):
        a, b = rd(F.README).split('\n'), rd(F.README_BEFORE).split('\n')
        self.assertTrue(F.readme_ok(a, b))
        self.assertFalse(F.readme_ok(b, b))
        for k, x in ((3, 'x'), (45, ' `--plan 1041`'), (45, ' `--plan 1044`')):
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
