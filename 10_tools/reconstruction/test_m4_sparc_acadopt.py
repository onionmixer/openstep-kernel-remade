#!/usr/bin/env python3
"""tests of m4_sparc_acadopt.py and pre1037_tree.py (plan 1037): text and notice, the p02 comparison and its rejections, COMMON symbols, __bss set, command lines, unit rule,
document rows, ledger, restore."""
import os, sys, copy, json, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import macho_obj
import m4_sparc_acfm as X
import m4_sparc_acadopt as F
import pre1037_tree as T

U = 'autoconf'


def load():
    d = F.rb(F.p02obj(U))
    return macho_obj.parse(d), d


class Texts(unittest.TestCase):
    def test_texts(self):
        t, h, b = F.rt(F.src('01', U)), F.rt(X.part('02', X.HEAD)), F.rt(X.part('02', 'C')).lstrip('\n')
        self.assertTrue(F.texts_right(t, h, b) and F.texts_ok('01'))
        bad = [t[1:], t.replace('/* \n', '/*\n', 1), t.replace('\n */ \n', '\n */\n', 1), t.replace('John Seamons', 'J. Seamons'), t.replace('Modified 2026-12-20', 'Modified 2026-12-19'),
               t.replace('swapconf() has the one statement', 'x'), t.replace('nine COMMON symbols', 'COMMON symbols'), t.replace('in another form', 'in form'), t.replace('no symbol in the original', 'names'),
               t.replace('extern int\t\t\tcpu;', 'extern short\t\t\tcpu;'), t.replace('#define DK_MAX\t\t32', '#define DK_MAX\t\t4'), t.replace('devo_spare[9]', 'devo_spare[8]'),
               t.replace('long\t\tdk_read[DK_MAX];\n', ''), t.replace('dumplo = 0;', 'dumplo = 1;'), t.replace('1 << slot', '2 << slot'), t.replace('\n', '\r\n'), t + '\n',
               t.replace('and variable names', 'and probe names').replace('static and variable', 'static and probe'), t.replace(' * autoconf.c -- ', ' * Copyright\n * autoconf.c -- '),
               t.replace('#import <sys/types.h>', '/* x */\n#import <sys/types.h>'), t.replace('#import <sys/types.h>', '#import <sys/types.h>\n#import <sys/dk.h>')]
        for i, x in enumerate(bad):
            self.assertNotEqual(x, t, i)
            self.assertFalse(F.texts_right(x, h, b), i)


class Objects(unittest.TestCase):
    def test_same_as_p02(self):
        ob, d = load()
        self.assertEqual(F.same_as_p02(ob, d, ob, d), (True, True))

        def bad(change, nd=d):
            m = copy.deepcopy(ob)
            change(m)
            self.assertFalse(F.same_as_p02(m, nd, ob, d)[0])
        first = lambda m, k: next(y for y in m['symbols'] if y['kind'] == k and not y['stab'])
        local = lambda m: next(y for y in m['symbols'] if y['name'] == '_zs_unit' and not y['stab'])
        sect = lambda m, n: next(s for s in m['sections'] if s['sectname'] == n)
        bad(lambda m: first(m, 'SECT').update(value=first(m, 'SECT')['value'] + 4))
        bad(lambda m: first(m, 'SECT').update(name='_other'))
        bad(lambda m: first(m, 'SECT').update(desc=1))
        bad(lambda m: first(m, 'UNDF').update(name='_other'))
        bad(lambda m: first(m, 'COMMON').update(value=16))
        bad(lambda m: first(m, 'COMMON').update(name='_other'))
        bad(lambda m: local(m).update(name='_zs_unit.3'))                       # a serial number that p02 does not have
        bad(lambda m: local(m).update(ext=True, type=0xf))
        bad(lambda m: m.update(flags=m['flags'] ^ 1))
        bad(lambda m: m['symbols'].append(dict(first(m, 'SECT'), index=9999)))
        for n in ('__text', '__data'):
            x = bytearray(d)
            x[sect(ob, n)['offset'] + sect(ob, n)['size'] - 3] ^= 1
            bad(lambda m: None, bytes(x))
            bad(lambda m: sect(m, n)['relocs'][0].update(address=sect(m, n)['relocs'][0]['address'] + 4))
            bad(lambda m: sect(m, n)['relocs'].reverse())

    def test_commons(self):
        ob, d = load()
        self.assertTrue(F.commons_right(ob))
        com = [i for i, y in enumerate(ob['symbols']) if y['kind'] == 'COMMON' and not y['stab']]
        self.assertEqual(len(com), 9)

        def bad(change):
            m = copy.deepcopy(ob)
            change(m)
            self.assertFalse(F.commons_right(m))
        for i in com:
            bad(lambda m: m['symbols'][i].update(value=m['symbols'][i]['value'] + 8))
            bad(lambda m: m['symbols'][i].update(name='_other'))
            bad(lambda m: m['symbols'][i].update(kind='UNDF', value=0))
        bad(lambda m: m['symbols'].append(dict(m['symbols'][com[0]], name='_one_more')))
        bad(lambda m: m['sections'].append(dict(m['sections'][0], sectname='__bss')))

    def test_bss_set(self):
        a = ['S%d' % i for i in range(F.N_BSS)]
        self.assertTrue(F.bss_set_right(a, list(a)))
        for x, y in ((a, a[1:]), (a, a + ['x']), (a, a[1:] + ['x']), (a[1:], a[1:]), (a[1:] + [a[1]], a[1:] + [a[1]])):
            self.assertFalse(F.bss_set_right(x, y))


class Rules(unittest.TestCase):
    def test_lines(self):
        r, e = F.probe_lines('01')
        self.assertEqual((len(r), len(e)), (2, 1))
        for a, b in zip(r, X.commands('02')[0]):
            self.assertEqual(len(a.split()), len(b.split()))
            self.assertEqual(sum(x != y for x, y in zip(a.split(), b.split())), 1 if '-o' in a.split() else 0)
        L, E = F.lines_now()
        self.assertEqual((len(L), len(E), E[-2:]), (592, 297, ['EXPECT V1037__S4_064__atou.o', 'EXPECT V1037__S4_065__autoconf.o']))
        b = F.rt(F.BASE_CMD[0])
        for a in ((b.replace('EXPECT ' + F.BASE_LAST, 'EXPECT x.o'), r, e, '01'), (b, r[::-1], e, '01'), (b, r[:1], e, '01'), (b, r, e, '02'), (b, r, [], '01')):
            self.assertRaises((AssertionError, IndexError), F.adopt_lines, *a)
        for n in ('04', '00', '1'):
            self.assertRaises(AssertionError, F.check_nn, n)

    def test_unit_ok(self):
        u = dict(same_as_p02=True, commons_exact=True, stderr_empty=True, dep_ok=True, cmd_status=['0', '0'], data=dict(ok=True), status='supported', supported=True)
        self.assertTrue(F.unit_ok(u))
        for k, v in (('same_as_p02', False), ('commons_exact', False), ('stderr_empty', False), ('dep_ok', False), ('cmd_status', ['0', '1']), ('data', dict(ok=False)), ('data', None),
                     ('status', 'gate'), ('supported', False)):
            self.assertFalse(F.unit_ok(dict(u, **{k: v})), k)
            self.assertFalse(F.unit_ok({a: b for a, b in u.items() if a != k}), k)
        S = {k: True for k in F.ACCEPT_KEYS}
        self.assertTrue(F.accept(S))
        for k in F.ACCEPT_KEYS:
            self.assertFalse(F.accept(dict(S, **{k: False})) or F.accept({a: b for a, b in S.items() if a != k}))

    def test_ledger(self):
        s = X.spec(U)
        nm = [a for a, b, c in s['funcs'] if a not in s['local_text']]
        self.assertEqual((len(nm), len(s['local_text'])), (36, 6))
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, nm, [], True), (835, {'OBJECT_MATCH': 699, 'CODE_BSS_INFERRED': 136}))
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, nm, [], False), (None, None))


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


class Documents(unittest.TestCase):
    def test_rows(self):
        p, h = F.OVL[U], F.sha(F.OVL[U])
        rows, md = [l.split('\t') for l in rd(T.PROV).split('\n') if l], rd(T.MODS).split('\n')
        self.assertTrue(F.provenance_ok(rows, h) and F.modifications_ok(md))
        mine = [x for x in rows if x[0] == p]
        self.assertFalse(F.provenance_ok([x for x in rows if x[0] != p], h) or F.provenance_ok(rows + mine, h) or F.provenance_ok(rows, '0' * 64))
        self.assertFalse(F.provenance_ok([['other'] + mine[0][1:]] + rows, h))                  # the tag in another row
        for i in range(1, 7):
            self.assertFalse(F.provenance_ok([x[:i] + ['-'] + x[i + 1:] if x[0] == p else x for x in rows], h), i)
        self.assertFalse(F.modifications_ok([l for l in md if F.TAG not in l]) or F.modifications_ok(md + [l for l in md if F.TAG in l]))
        self.assertFalse(F.modifications_ok([l.replace(F.COMMIT, 'x') if F.TAG in l else l for l in md]))

    def test_readme(self):
        a, b = rd(F.README).split('\n'), rd(F.README_BEFORE).split('\n')
        self.assertTrue(F.readme_ok(a, b))
        self.assertFalse(F.readme_ok(b, b))
        for k, x in ((3, 'x'), (45, ' `--plan 1035`'), (45, ' `--plan 1037`')):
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
