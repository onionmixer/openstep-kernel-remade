#!/usr/bin/env python3
"""tests of m4_sparc_srmadopt.py (plan 1028): the p07 comparison and its rejections, the __bss inference with the data pointer, notices, command lines,
dependency output, unit rule, README, document rows."""
import os, sys, copy, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import macho_obj
import m4_sparc_srm as X
import m4_sparc_srmadopt as F
import m5_sparc_probe as P


def load(u):
    d = F.rb(F.p07obj(u))
    return macho_obj.parse(d), d


class T(unittest.TestCase):
    def test_same_as_p07(self):
        for u in F.UNITS:
            ob, d = load(u)
            ok = lambda n, nd=d: F.same_as_p07(u, n, nd, ob, d)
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
            bad(lambda m: hdr(m).update(name='_other'))                                              # a COMMON p07 does not have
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
            for name in F.NO_USER[u]:                                                                # one of the seven gets a user
                bad(lambda m: ext(m).update(symbolnum=next(y for y in m['symbols'] if y['name'] == name)['index']))
        self.assertEqual({u: len(X.own_commons(u)) - len(F.NO_USER[u]) for u in F.UNITS}, dict(sparc_init=8, srmmu_init=5, rmap=0))

    def test_serial(self):
        ob, d = load('srmmu_init')
        loc = [y['name'] for y in ob['symbols'] if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
        self.assertEqual(sorted(x.split('.')[0] for x in loc), ['_next', '_unused'])
        self.assertEqual(F.view_no_serial(ob, d)[1], ['_next', '_unused'])
        self.assertEqual([F.view_no_serial(*load(u))[1] for u in ('sparc_init', 'rmap')], [[], []])

        def same(sym, **k):
            m = copy.deepcopy(ob)
            next(y for y in m['symbols'] if y['name'] == sym and not y['stab']).update(k)
            return F.same_as_p07('srmmu_init', m, d, ob, d)[0]
        n = next(x for x in loc if x.startswith('_next'))
        self.assertTrue(same(n, name='_next.7'))
        for k in (dict(name='_other.7'), dict(name='_next'), dict(name='_next.x'), dict(value=0), dict(ext=True, type=0xf)):
            self.assertFalse(same(n, **k), k)
        self.assertFalse(same('_old_memlist', name='_old_memlist.3'))                                # an external name keeps every letter

    def test_bss(self):
        O = P.OrigImg('sparc')
        p = F.p07obj('sparc_init')
        good = F.bss_of(O, p, '0xf013155c')
        self.assertTrue(good['ok'] and good['classification'] == 'CODE+BSS_INFERRED' and all(good['checks'].values()) and len(good['checks']) == 10)
        self.assertFalse(F.bss_of(O, p, '0xf0131560')['ok'])
        self.assertFalse(F.bss_of(O, p, None)['ok'])
        z = F.Z.analyse(O, 'x.o', p)
        q = dict(address=20, symbolnum=3, pcrel=False, length=2, extern=False, type=0, scattered=False)
        base = dict(z=z, pointers=[q], bss_index=3, obj_word=0xc60, image_word=0xf013155c, l1_place=0xf013155c, in_image_bss=lambda a, b: True,
                    symbols_inside=lambda a, b: [], others=[(0xf013149c, 0xf013155c, 'below')])
        I = lambda **k: F.bss_infer(**dict(base, **k))
        self.assertTrue(I()['ok'])
        rec = copy.deepcopy(z['records'])
        lo = next(x for x in rec if x['type'] == 'LO10')
        lo['field'] += 4
        bads = [dict(z=dict(z, problems=[])), dict(z=dict(z, problems=z['problems'] + ['y'])), dict(z=dict(z, problems=['unsupported VANILLA length 2 pcrel 0 at __DATA,__data+0x18'])),
                dict(z=dict(z, records=rec)), dict(z=dict(z, records=[x for x in z['records'] if x['type'] != 'HI22'])), dict(z=dict(z, records=[])),
                dict(pointers=[]), dict(pointers=[q, q]), dict(obj_word=0xc64), dict(obj_word=0xc5c), dict(obj_word=None), dict(image_word=0xf0131560), dict(bss_index=2),
                dict(in_image_bss=lambda a, b: False), dict(symbols_inside=lambda a, b: ['_x']), dict(others=[(0xf013155e, 0xf0131570, 'o')]), dict(l1_place=0xf0131558)]
        bads += [dict(pointers=[dict(q, **k)]) for k in (dict(address=24), dict(type=1), dict(length=1), dict(pcrel=True), dict(extern=True), dict(scattered=True), dict(symbolnum=2))]
        for k in bads:
            x = I(**k)
            self.assertFalse(x['ok'] or x['classification'], k)

    def test_notices(self):
        t = {u: open(F.src('01', u), encoding='latin1').read() for u in F.UNITS}
        self.assertTrue(F.notices_ok(t))
        S = t['sparc_init']
        for b in (S[1:], S.replace('Modified 2026-12-19', 'Modified 2026-12-18'), S.replace('1992, 1993, 1994 NeXT Computer', '1992 NeXT Computer'), S.replace('NeXTMach next/machargs.c:\n', ''),
                  S.replace('Copyright (c) 1987, 1988 NeXT, Inc.', ''), S.replace('zero_fill_data()', ''), S + '/* Copyright */'):
            self.assertNotEqual(b, S)
            self.assertFalse(F.notices_ok(dict(t, sparc_init=b)))
        for u in ('srmmu_init', 'rmap'):
            self.assertFalse(F.notices_ok(dict(t, **{u: t[u] + '/* Copyright */'})))

    def test_pair_payload(self):
        import sparc_reloc as R
        ob, d = load('sparc_init')
        m = copy.deepcopy(ob)
        t = next(s for s in m['sections'] if s['sectname'] == '__text')
        p = [pair for i, r, pair in R.entries(t['relocs']) if pair is not None][0]
        p = p if isinstance(p, dict) else t['relocs'][p]
        p['address' if 'address' in p else 'value'] += 4
        self.assertFalse(F.same_as_p07('sparc_init', m, d, ob, d)[0])

    def test_lines(self):
        r, e = F.probe_lines('01')
        self.assertEqual((len(r), len(e)), (6, 3))
        for a, b in zip(r, X.commands('07')[0]):
            self.assertLessEqual(sum(x != y for x, y in zip(a.split(), b.split())), 1)
            self.assertEqual(len(a.split()), len(b.split()))
        L, E = F.lines_now()
        self.assertEqual((len(L), len(E), E[-1], E[288]), (580, 291, 'EXPECT V1028__S4_059__rmap.o', 'EXPECT V1028__S4_057__sparc_init.o'))
        with open(F.BASE_CMD[0]) as f:
            b = f.read()
        self.assertRaises(AssertionError, F.adopt_lines, b.replace('EXPECT ' + F.BASE_LAST, 'EXPECT x.o'), r, e, '01')
        self.assertRaises(AssertionError, F.adopt_lines, b, r, e[::-1], '01')
        self.assertRaises(AssertionError, F.adopt_lines, b, r[:4], e[:2], '01')
        self.assertRaises(AssertionError, F.check_nn, '04')

    def test_dependencies(self):
        st, ok = F.pstage('01'), 'rmap.o: src/src/machdep/sparc/rmap.c src/src/bsd/sys/types.h \\\n  src/src/bsd/sys/cdefs.h\n'
        self.assertTrue(F.dep_ok_text(ok, 'rmap', st)[0])
        for t in ('', 'x.o: src/src/machdep/sparc/rmap.c', 'rmap.o:', 'rmap.o: src/src/bsd/sys/types.h src/src/machdep/sparc/rmap.c', ok + ' /usr/include/stdio.h', ok + ' src/src/no_such.h'):
            self.assertFalse(F.dep_ok_text(t, 'rmap', st)[0], t)

    def test_unit_ok(self):
        base = dict(equal_probe=True, logs_equal_probe=True, stderr_empty=True, cmd_status=['0', '0'], equal_p07=True, data=dict(ok=True))
        om = dict(base, status='supported', supported=True, bss=None)
        cb = dict(base, status='text and data supported, bss unverified', supported=False, bss_only_unverified=True, bss=dict(ok=True, classification='CODE+BSS_INFERRED'))
        self.assertTrue(F.unit_ok('rmap', om) and F.unit_ok('srmmu_init', om) and F.unit_ok('sparc_init', cb))
        self.assertFalse(F.unit_ok('rmap', cb) or F.unit_ok('sparc_init', om))
        for n, u in (('rmap', om), ('sparc_init', cb)):
            for k, v in (('equal_probe', False), ('logs_equal_probe', False), ('stderr_empty', False), ('cmd_status', ['0', '1']), ('equal_p07', False), ('data', dict(ok=False)),
                         ('data', None), ('status', 'gate')):
                self.assertFalse(F.unit_ok(n, dict(u, **{k: v})), k)
        self.assertFalse(F.unit_ok('rmap', dict(om, supported=False)))
        for k, v in (('bss_only_unverified', False), ('bss', None), ('bss', dict(ok=False, classification='CODE+BSS_INFERRED')), ('bss', dict(ok=True, classification=None))):
            self.assertFalse(F.unit_ok('sparc_init', dict(cb, **{k: v})), k)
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
        c = list(a); c[45] += ' `--plan 1026`'
        self.assertFalse(F.readme_ok(c, b))
        rows = [l.split('\t') for l in rd('07_kernel/PROVENANCE.tsv') if l]
        md = rd('07_kernel/MODIFICATIONS.md')
        for u in F.UNITS:
            self.assertTrue(F.provenance_ok(rows, u, F.sha(F.OVL[u])) and F.modifications_ok(md, u))
            self.assertFalse(F.provenance_ok(rows, u, '0' * 64))
            self.assertFalse(F.provenance_ok(rows + [x for x in rows if x[0] == F.OVL[u]], u, F.sha(F.OVL[u])))
            self.assertFalse(F.modifications_ok([l for l in md if F.REL[u] not in l], u))
        self.assertTrue(F.texts_ok('01') and F.p07_ok())

    def test_ledger(self):
        nm = {u: [a for a, b, c in X.spec(u)['funcs'] if a not in X.spec(u)['local_text']] for u in F.UNITS}
        om, cb = nm['srmmu_init'] + nm['rmap'], nm['sparc_init']
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, om, cb, True), (652, {'OBJECT_MATCH': 580, 'CODE_BSS_INFERRED': 72}))
        self.assertEqual(F.PPA.ledger(F.LEDGER_BEFORE, om, cb, False), (None, None))


if __name__ == '__main__':
    unittest.main()
