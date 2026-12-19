#!/usr/bin/env python3
"""tests of m4_sparc_pradopt.py and pre1035_tree.py (plan 1035): texts and notices, the p02 comparison and its rejections, the __bss inference, command lines, unit rule,
document rows, ledger, restore."""
import os, sys, copy, json, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import macho_obj
import m5_sparc_probe as P
import m4_sparc_promm as X
import m4_sparc_pradopt as F
import pre1035_tree as T


def load(u):
    d = F.rb(F.p02obj(u))
    return macho_obj.parse(d), d


class Texts(unittest.TestCase):
    def test_texts(self):
        t, h, b = {u: F.rt(F.src('01', u)) for u in F.UNITS}, F.rt(X.part('02', X.HEAD)), F.bodies()
        self.assertTrue(F.texts_right(t, h, b) and F.texts_ok('01'))
        p, a = t['prom'], t['atou']
        bad = [p[1:], p.replace('Modified 2026-12-20', 'Modified 2026-12-19'), p.replace('Avie Tevanian', 'A. Tevanian'), p.replace('@(#)sys.c', '@(#)sys.x'),
               p.replace('@(#)prf.c', '@(#)prf.x'), p.replace('Added C versions', 'Added'), p.replace('prom_strcmp() is close to', 'x'), p.replace('extern void\tpanic();\n', ''),
               p.replace('extern void\tpanic();', 'extern int\tpanic();'), p.replace('*strncpy(), *strrchr()', 'strncpy(), *strrchr()'), p.replace('prom_printf(char *, ...);', 'prom_printf();'),
               p.replace('extern void\tpanic();', 'extern void\tpanic();\nextern int\tprom_boot();'), p.replace('rv_pad192[18]', 'rv_pad192[17]'), p.replace('"stdin-path"', '"stdin_path"'),
               p.replace('#import <stdarg.h>\n', ''), p.replace('\n', '\r\n'), p + '\n', p.replace('static and variable names', 'probe names')]
        for i, x in enumerate(bad):
            self.assertNotEqual(x, p, i)
            self.assertFalse(F.texts_right(dict(t, prom=x), h, b), i)
        for x in (a + '/* Copyright */', a.replace('#import <sys/types.h>', '#import <sys/param.h>'), a.replace('val << 4', 'val << 3'), a.replace('#import', '/* probe */\n#import')):
            self.assertNotEqual(x, a)
            self.assertFalse(F.texts_right(dict(t, atou=x), h, b))

    def test_declared(self):
        self.assertEqual(F.declared('extern char\t*a(), b(char *, ...);\n/* extern int c(); */\nextern struct x\t*d;\nint e();\n'), ['a', 'b', 'd'])
        self.assertEqual((len(F.NEED), len(set(F.NEED))), (22, 22))


class Objects(unittest.TestCase):
    def test_same_as_p02(self):
        for u in F.UNITS:
            ob, d = load(u)
            self.assertEqual(F.same_as_p02(u, ob, d, ob, d), (True, True))

            def bad(change, nd=d):
                m = copy.deepcopy(ob)
                change(m)
                self.assertFalse(F.same_as_p02(u, m, nd, ob, d)[0], u)
            first = lambda m, k: next(y for y in m['symbols'] if y['kind'] == k and not y['stab'])
            text = lambda m: next(s for s in m['sections'] if s['sectname'] == '__text')
            bad(lambda m: first(m, 'SECT').update(value=first(m, 'SECT')['value'] + 4))
            bad(lambda m: first(m, 'SECT').update(name='_other'))
            bad(lambda m: first(m, 'SECT').update(desc=1))
            bad(lambda m: m.update(flags=m['flags'] ^ 1))
            bad(lambda m: m['symbols'].append(dict(first(m, 'SECT'), index=9999)))
            for s in [q for q in ob['sections'] if q['sectname'] in ('__text', '__data')]:
                x = bytearray(d)
                x[s['offset'] + s['size'] - 3] ^= 1
                bad(lambda m: None, bytes(x))
            if u == 'prom':
                bad(lambda m: first(m, 'UNDF').update(name='_other'))
                bad(lambda m: text(m)['relocs'][0].update(address=text(m)['relocs'][0]['address'] + 4))
                bad(lambda m: text(m)['relocs'].reverse())

    def test_serial(self):
        ob, d = load('prom')
        loc = [y['name'] for y in ob['symbols'] if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
        self.assertEqual(sorted(x.split('.')[0] for x in loc), ['_idprom', '_idprom_len', '_path', '_path', '_prom_findparent', '_root'])

        def same(sym, **k):
            m = copy.deepcopy(ob)
            next(y for y in m['symbols'] if y['name'] == sym and not y['stab']).update(k)
            return F.same_as_p02('prom', m, d, ob, d)[0]
        n = sorted(x for x in loc if x.startswith('_path'))
        self.assertTrue(same(n[0], name='_path.7') and same(n[1], name='_path.8'))
        for k in (dict(name='_other.7'), dict(name='_path'), dict(name='_path.x'), dict(value=0), dict(ext=True, type=0xf)):
            self.assertFalse(same(n[0], **k), k)
        self.assertFalse(same('_prom_findparent', name='_prom_findparent.3'))
        self.assertFalse(same('_prom_boot', name='_prom_boot.3'))

    def test_bss(self):
        O = P.OrigImg('sparc')
        z, o = F.Z.analyse(O, 'x.o', F.p02obj('prom')), F.others38()
        g = F.bss_judge(z, X.B0, o)
        self.assertTrue(g['ok'] and g['classification'] == 'CODE+BSS_INFERRED' and len(g['checks']) == 6 and all(g['checks'].values()))
        self.assertEqual((g['neighbours']['below'][1], g['neighbours']['above'][0]), ('0xf0131560', '0xf013178c'))
        bads = [(dict(z, problems=['x']), X.B0, o), (dict(z, solve='2 candidates'), X.B0, o), (dict(z, checks=dict(z['checks'], aligned=False)), X.B0, o), (dict(z, checks={}), X.B0, o),
                (dict(z, references=16), X.B0, o), (dict(z, section=dict(z['section'], size=548)), X.B0, o), (dict(z, candidate=[X.B0 + 4, X.B1 + 4]), X.B0, o),
                (dict(z, negative_check=dict(detected=False)), X.B0, o), (z, X.B0 + 4, o), (z, None, o), (z, X.B0, o[1:]), (z, X.B0, o[1:] + [(X.B1 - 4, X.B1 + 4, 'other')]), (dict(z, candidate=None), X.B0, o)]
        for i, a in enumerate(bads):
            r = F.bss_judge(*a)
            self.assertFalse(r['ok'] or r['classification'], i)


class Rules(unittest.TestCase):
    def test_lines(self):
        r, e = F.probe_lines('01')
        self.assertEqual((len(r), len(e)), (4, 2))
        for a, b in zip(r, X.commands('02')[0]):
            self.assertEqual(sum(x != y for x, y in zip(a.split(), b.split())), 1 if '-o' in a.split() else 0)
            self.assertEqual(len(a.split()), len(b.split()))
        L, E = F.lines_now()
        self.assertEqual((len(L), len(E), E[-2:]), (590, 296, ['EXPECT V1035__S4_063__prom.o', 'EXPECT V1035__S4_064__atou.o']))
        b = F.rt(F.BASE_CMD[0])
        for a in ((b.replace('EXPECT ' + F.BASE_LAST, 'EXPECT x.o'), r, e, '01'), (b, r, e[::-1], '01'), (b, r[:2], e[:1], '01'), (b, r, e, '02')):
            self.assertRaises(AssertionError, F.adopt_lines, *a)
        for n in ('04', '00', '1'):
            self.assertRaises(AssertionError, F.check_nn, n)

    def test_unit_ok(self):
        base = dict(same_as_p02=True, stderr_empty=True, dep_ok=True, cmd_status=['0', '0'], data=dict(ok=True))
        om = dict(base, status='supported', supported=True, bss=None)
        cb = dict(base, status=X.BSS_STATUS, supported=False, bss_only_unverified=True, bss=dict(ok=True, classification='CODE+BSS_INFERRED'))
        self.assertTrue(F.unit_ok('atou', om) and F.unit_ok('prom', cb))
        self.assertFalse(F.unit_ok('atou', cb) or F.unit_ok('prom', om))
        for n, u in (('atou', om), ('prom', cb)):
            for k, v in (('same_as_p02', False), ('stderr_empty', False), ('dep_ok', False), ('cmd_status', ['0', '1']), ('data', dict(ok=False)), ('data', None), ('status', 'gate')):
                self.assertFalse(F.unit_ok(n, dict(u, **{k: v})), k)
        for k, v in (('bss_only_unverified', False), ('bss', None), ('bss', dict(ok=False, classification='CODE+BSS_INFERRED')), ('bss', dict(ok=True, classification=None))):
            self.assertFalse(F.unit_ok('prom', dict(cb, **{k: v})), k)
        self.assertFalse(F.unit_ok('atou', dict(om, supported=False)))
        S = {k: True for k in F.ACCEPT_KEYS}
        self.assertTrue(F.accept(S))
        for k in F.ACCEPT_KEYS:
            self.assertFalse(F.accept(dict(S, **{k: False})) or F.accept({a: b for a, b in S.items() if a != k}))

    def test_ledger(self):
        nm = {u: [a for a, b, c in X.spec(u)['funcs'] if a not in X.spec(u)['local_text']] for u in F.UNITS}
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, nm['atou'], nm['prom'], True), (799, {'OBJECT_MATCH': 663, 'CODE_BSS_INFERRED': 136}))
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, nm['atou'], nm['prom'], False), (None, None))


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
            self.assertFalse(F.provenance_ok([x for x in rows if x[0] != p], h))
            self.assertFalse(F.provenance_ok(rows + [x for x in rows if x[0] == p], h))
            self.assertFalse(F.provenance_ok(rows, dict(h, **{u: '0' * 64})))
            self.assertFalse(F.provenance_ok([x[:1] + ['darwin01'] + x[2:] if x[0] == p else x for x in rows], h))
            self.assertFalse(F.modifications_ok([l for l in md if not (F.TAG in l and '`v183.34/sparc/%s`' % F.REL[u] in l)]))
        for i in (2, 3, 4):                                                            # no commit, no lines, no notice named
            self.assertFalse(F.provenance_ok([x[:i] + ['-'] + x[i + 1:] if x[0] == F.OVL['prom'] else x for x in rows], h), i)

    def test_readme(self):
        a, b = rd(F.README).split('\n'), rd(F.README_BEFORE).split('\n')
        self.assertTrue(F.readme_ok(a, b))
        self.assertFalse(F.readme_ok(b, b))
        for k, x in ((3, 'x'), (45, ' `--plan 1032`'), (45, ' `--plan 1035`')):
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
