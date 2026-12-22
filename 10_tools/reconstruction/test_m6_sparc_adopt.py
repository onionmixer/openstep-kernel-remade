#!/usr/bin/env python3
"""tests of m6_sparc_adopt.py, pre1062_tree.py (plan 1062), pre1069_tree.py (plan 1069), pre1071_tree.py (plan 1071), pre1073_tree.py (plan 1073), pre1074_tree.py (plan 1074), pre1077_tree.py (plan 1077), pre1081_tree.py (plan 1081) and pre1086_tree.py (plan 1086)."""
import os, sys, copy, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m6_sparc_adopt as T
import pre1062_tree as PT

C = '10_tools/reconstruction/m6_sparc_specs/1062-adopt.json'


class Adopt(unittest.TestCase):
    def setUp(self):
        os.chdir(T.ROOT)
        self.c = T.load(C)

    def test_lines(self):
        us = T.units(self.c)
        r, e = T.lines_now(self.c, us)
        self.assertEqual((len(us), len(r), len(e)), (44, 732, 367))
        self.assertEqual([x.replace('V1062__', 'V1057__') for x in r[:644]], T.base_lines(self.c)[0])
        self.assertFalse([x for x in r + e if 'V1057__' in x or 'stage/P10' in x])
        self.assertTrue(all(' -arch sparc ' in x for x in r[644:]))
        self.assertEqual([(s['iteration'], s['plan']) for s, u, *_ in us if u['name'] == 'IOEthernet'], [('p01', 1062)])
        self.assertEqual(sum(' -fno-omit-frame-pointer' not in x for x in r[644:]), 28)                 # objc-runtime

    def test_two_units_of_one_name(self):
        c = copy.deepcopy(self.c)
        c['probes'][1]['skip'] = []
        with self.assertRaises(AssertionError):
            T.units(c)

    def test_changed_record(self):
        c = copy.deepcopy(self.c)
        c['probes'][0]['sha256'] = '0' * 64
        with self.assertRaises(AssertionError):
            T.units(c)

    def test_bss(self):
        import l1_sparc as L
        O = T.P.OrigImg('sparc')
        p = T.R + 'm6p1060-sparc-p04/out/P1060p04__audio_kern_server.o'
        x = dict(placements={k: '%#x' % v for k, v in L.placements_from_image(O.img, p).items() if v is not None and k != '__DATA,__bss'})
        z = T.bss_judge(self.c, O, [('a', p, x)], T.known_bss(self.c))['a']
        self.assertEqual((z['candidate'], z['conclusion'], z['against']), (['0xf01330e0', '0xf01330e4'], 'reference-inferred', 40))
        self.assertEqual(T.bss_judge(self.c, O, [('a', p, x)], [(0xf01330e2, 0xf01330e8, 'other')])['a']['conclusion'], 'fail')

    def test_lines_1069(self):
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1069-adopt.json')
        us = T.units(c)
        r, e = T.lines_now(c, us)
        self.assertEqual((len(us), len(r), len(e)), (3, 738, 370))
        self.assertEqual([x.replace('V1069__', 'V1062__') for x in r[:732]], T.base_lines(c)[0])
        self.assertTrue(all(' -arch sparc ' in x and ' -O3 ' in x for x in r[732:]))
        known = T.known_bss(c)                                                          # the places of plan 1062 included, by name those of the base run
        base = [l.split()[1] for l in T.base_lines(c)[1]]
        self.assertEqual((len(known), {T.KSA.norm(n) for _, _, n in known}), (47, set(T.FA.bss_objects(T.R + c['base']['run'], base))))
        self.assertEqual(T.bss_judge(c, None, [], known), {})

    def test_pre1069(self):
        import json, pre1069_tree as P9
        with open(P9.TABLE, encoding='utf-8') as f:
            J = json.load(f)
        self.assertEqual((J['plan'], len(J['files']), len(J['provenance_rows']), len(J['modifications_rows'])), (1069, 3, 3, 3))
        for p, k in ((P9.PROV, 'provenance_rows'), (P9.MODS, 'modifications_rows')):
            if J['files'][0] not in open(p, encoding='utf-8').read() and not os.path.exists(J['files'][0]):
                self.skipTest('a restored tree')
            with open('10_tools/reconstruction/pre1071.json', encoding='utf-8') as f:
                later = json.load(f)
            if later['files'][0] in open(p, encoding='utf-8').read():
                self.skipTest('the tree after plan 1071: run it in the tree of pre1071_tree.py')
            with open(p, encoding='utf-8', newline='') as f:
                self.assertEqual(P9.shab(P9.undo(f.read(), [(r + '\n', '') for r in J[k]]).encode('utf-8')), J['documents'][p])

    def test_lines_1071(self):
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1071-adopt.json')
        us = T.units(c)
        r, e = T.lines_now(c, us)
        self.assertEqual(([x[1]['name'] for x in us], len(r), len(e)), (['sparcfb', 'driverServerServer', 'objc_support'], 744, 373))
        self.assertEqual([x.replace('V1071__', 'V1069__') for x in r[:738]], T.base_lines(c)[0])
        self.assertEqual([' -O3 ' in x for x in r[738:]], [True, True] + [False] * 4)
        self.assertTrue(all(' -arch sparc ' in x and '@R/stage' not in x for x in r[738:]))
        self.assertTrue(all(x.endswith(' -o stage/' + n[7:]) for x, n in zip(r[739::2], e[370:])))
        self.assertEqual(len(T.known_bss(c)), 47)

    def test_debug_only(self):
        import copy
        p = 'm6p1071-sparc-p01', 'P1071p01__IODisplay.o', 'm3p1069-cc', 'V1069__M6__IODisplay.o'
        self.assertTrue(T.debug_only(*p))
        self.assertFalse(T.debug_only(*p[2:], *p[2:]))                                       # no difference at all
        a = T.A.canon(T.R + p[0] + '/out/' + p[1], p[0])[0]
        good = T.no_debug(a)
        ext = [(i, j) for i, s in enumerate(a['sections']) for j, x in enumerate(s['relocs']) if x.get('extern')]
        plain = [i for i, y in enumerate(a['symbols']) if not y['stab']]
        stab = [i for i, y in enumerate(a['symbols']) if y['stab']]

        def change(f):
            b = copy.deepcopy(a)
            f(b)
            return T.no_debug(b)
        i, j = ext[0]
        self.assertEqual(change(lambda b: b['symbols'][stab[0]].update(name='x')), good)
        self.assertNotEqual(change(lambda b: b['symbols'][plain[0]].update(value=99)), good)
        self.assertNotEqual(change(lambda b: b['symbols'][plain[0]].update(desc=99)), good)
        self.assertNotEqual(change(lambda b: b['sections'][0].update(align=9)), good)
        self.assertNotEqual(change(lambda b: b['sections'][0].update(data='00' + b['sections'][0]['data'][2:])), good)
        self.assertNotEqual(change(lambda b: b['sections'][i]['relocs'][j].update(address=1)), good)
        other = [k for k in plain if a['symbols'][k]['index'] != a['sections'][i]['relocs'][j]['symbolnum']][0]
        self.assertNotEqual(change(lambda b: b['sections'][i]['relocs'][j].update(symbolnum=a['symbols'][other]['index'])), good)
        self.assertIsNone(change(lambda b: b['sections'][i]['relocs'][j].update(symbolnum=a['symbols'][stab[0]]['index'])))

    def test_lines_1073(self):
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1073-adopt.json')
        us = T.units(c)
        r, e = T.lines_now(c, us)
        self.assertEqual((len(us), len(r), len(e)), (23, 790, 396))
        self.assertEqual([x.replace('V1073__', 'V1071__') for x in r[:744]], T.base_lines(c)[0])
        self.assertTrue(all(x.count(' @ABS/') == 1 and ' -arch sparc ' in x for x in r[744:]))
        with open(T.R + 'tools/m3p1073-cc.cmd') as f:
            t = f.read().split('\n')
        self.assertEqual((t[1], sum(x.startswith('ABSROOT') for x in t)), ('ABSROOT sparc', 1))
        self.assertEqual(len(T.known_bss(c)), 48)

    def test_stabs(self):
        self.assertEqual(T.stab_text('a:T36=s20x:1,0,32;p:37=*2,32,32;f:/12,64,8;;'), ('a:T#=s20x:#,0,32;p:#=*#,32,32;f:/1#,64,8;;', [[36, True], [1, False], [37, True], [2, False], [2, False]]))
        self.assertEqual(T.stab_text('b:t39=ar1;0;2;1'), ('b:t#=ar#;0;2;#', [[39, True], [1, False], [1, False]]))
        self.assertEqual(T.stab_text('-[A b:c:]:f40=*41=xsid:'), ('-[A b:c:]:f#=*#=xsid:', [[40, True], [41, True]]))
        self.assertEqual(T.stab_text('n:F1,n,m')[0], 'n:F#,n,m')
        for bad in ('a:t3=q4', 'a:t3=s4x:1,0;;', 'a:t1 2'):
            with self.assertRaises((AssertionError, AttributeError, IndexError, ValueError)):
                T.stab_text(bad)
        rec = lambda *t: [[dict(type=128, desc=0), *T.stab_text(x)] for x in t]
        add = [' :T#=ea:0,;', 'n:t#']
        old = rec('i:t1=r1;0;9;', 's:T2=s4x:1,0,32;;', 'v:G2')
        mid = rec('i:t1=r1;0;9;', ' :T2=ea:0,;', 'n:t2')
        self.assertTrue(T.stabs_plus(old, mid + rec('s:T3=s4x:1,0,32;;', 'v:G3'), add))
        self.assertFalse(T.stabs_plus(old, mid + rec('s:T3=s4x:1,0,32;;', 'v:G2'), add))              # a type that is now the added one
        self.assertFalse(T.stabs_plus(old, mid + rec('s:T3=s4x:3,0,32;;', 'v:G3'), add))              # another type of a field
        self.assertFalse(T.stabs_plus(old, mid + rec('s:T3=s8x:1,0,32;;', 'v:G3'), add))              # another size
        self.assertFalse(T.stabs_plus(old, mid + rec('s:T3=s4x:1,0,32;;'), add))                     # one record less
        self.assertFalse(T.stabs_plus(old, rec('i:t1=r1;0;9;', ' :T2=ea:1,;', 'n:t2', 's:T3=s4x:1,0,32;;', 'v:G3'), add))   # another value
        self.assertFalse(T.stabs_plus(old, old, add))
        x = mid + rec('s:T3=s4x:1,0,32;;', 'v:G3')
        x[-1][0] = dict(type=128, desc=1)
        self.assertFalse(T.stabs_plus(old, x, add))

    def test_header_only(self):
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1073-adopt.json')
        add, a, b = c['debug_only_header']['added'], T.R + 'm3p1073-cc/out/', T.R + 'm3p1071-cc/out/'
        x = 'V10%s__L2_317__kern_notify.o'
        self.assertTrue(T.header_only('m3p1073-cc', x % 73, 'm3p1071-cc', x % 71, add))
        self.assertFalse(T.header_only('m3p1073-cc', x % 73, 'm3p1071-cc', x % 71, add[:1]))
        self.assertFalse(T.header_only('m3p1071-cc', x % 71, 'm3p1071-cc', x % 71, add))
        self.assertFalse(T.header_only('m3p1073-cc', x % 73, 'm3p1071-cc', 'V1071__L2_335__ux_exception.o', add))

    def test_bss_1073(self):
        import json
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1073-adopt.json')
        with open(c['probes'][0]['record']) as f:
            U = json.load(f)['units']
        O, known = T.P.OrigImg('sparc'), T.known_bss(c)
        F = [(u, T.R + 'm6p1073-sparc-p01/out/P1073p01__%s.o' % u, x) for u, x in U.items() if x['zero_fill']]
        z = T.bss_judge(c, O, F, known)
        self.assertEqual((len(z), sorted(u for u in z if z[u]['conclusion'] != 'reference-inferred')), (12, ['SCSIGenericKern']))
        self.assertEqual((z['kmGraphics']['candidate'], z['SCSIGenericKern']['conclusion']), (['0xf0132078', '0xf0132f3d'], 'gap-inferred'))
        d = dict(c)
        del d['bss_pointer'], d['bss_unreferenced']                                          # without the two rules both are refused
        self.assertEqual(sorted(u for u, v in T.bss_judge(d, O, F, known).items() if v['conclusion'] == 'fail'), ['SCSIGenericKern', 'kmGraphics'])
        self.assertEqual(T.bss_judge(dict(c, bss_pointer={'kmGraphics': 20}), O, F, known)['kmGraphics']['conclusion'], 'fail')
        for g in (['0xf013124c', '0xf0131254'] + c['bss_unreferenced']['SCSIGenericKern'][2:], ['0xf0131250', '0xf0131254'] + c['bss_unreferenced']['SCSIGenericKern'][2:], c['bss_unreferenced']['SCSIGenericKern'][:3] + ['other']):
            self.assertEqual(T.bss_judge(dict(c, bss_unreferenced={'SCSIGenericKern': g}), O, F, known)['SCSIGenericKern']['conclusion'], 'fail')
        self.assertEqual(T.bss_judge(dict(c, bss_pointer={}, bss_unreferenced={'kmGraphics': ['0xf0132078', '0xf0132f3d', 'kmDevice', 'x']}), O, F, known)['kmGraphics']['conclusion'], 'fail')

    def test_lines_1077(self):                                   # plan 1077 (D407): the base lines have @ABS/, no new unit has
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1077-adopt.json')
        us = T.units(c)
        r, e = T.lines_now(c, us)
        self.assertEqual((len(us), len(r), len(e), len(T.known_bss(c))), (7, 804, 403, 60))
        self.assertEqual([x.replace('V1077__', 'V1073__') for x in r[:790]], T.base_lines(c)[0])
        self.assertEqual((T.has_abs(r), T.has_abs(r[790:]), T.has_abs(['RUN cc -c a@ABS/b.c'])), (True, False, False))
        with open(T.R + 'tools/m3p1077-cc.cmd') as f:
            t = f.read().split('\n')
        self.assertEqual((t[1], sum(x.startswith('ABSROOT') for x in t)), ('ABSROOT sparc', 1))

    def test_rest(self):
        import copy, json
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1077-adopt.json')
        us, bd = T.units(c), T.R + 'm3p1073-cc/out/'
        bn = [x.split()[1] for x in T.base_lines(c)[1]]
        with open(c['probes'][0]['record']) as f:
            U = json.load(f)['units']
        S = {'units': {}}
        for _, u, _, _, _, _ in us:
            x = U[u['name']]
            d = u['kind'] == 'data'
            S['units'][u['name']] = dict(text=None if d else x['placements']['__TEXT,__text'], bytes=x['sizes'].get('__TEXT,__text', 0), **({'data': [u['section'], x['placements'][u['section']], x['sizes'][u['section']]]} if d else {}))
        v = T.rest_check(c, us, S, bd, bn)
        self.assertEqual((v['ok'], len(v['units']), v['overlap']), (True, 7, []))
        self.assertFalse(T.rest_check(dict(c, rest=[c['rest'][0], '0' * 64]), us, S, bd, bn)['ok'])                # another record
        self.assertFalse(T.rest_check(c, us, S, bd, bn[1:])['ok'])                                                  # another set of objects
        self.assertFalse(T.rest_check(c, us, S, T.R + 'm3p1073-cc/out/', bn[:-1] + [bn[0]])['ok'])
        for n, k, x in (('memcpy', 'text', '0xf00c6258'), ('memcpy', 'bytes', 88), ('memcpy', 'bytes', 0), ('objc_vers', 'data', ['__DATA,__data', '0xf00fa390', 170]), ('objc_vers', 'data', ['__TEXT,__const', '0xf00fa390', 173])):
            B_ = copy.deepcopy(S)
            B_['units'][n][k] = x
            self.assertFalse(T.rest_check(c, us, B_, bd, bn)['ok'], (n, k, x))
        B_ = copy.deepcopy(S)                                    # two units at one place
        B_['units']['objc_vers']['data'] = list(S['units']['libDriver_vers']['data'])
        v = T.rest_check(c, us, B_, bd, bn)
        self.assertEqual((v['ok'], len(v['overlap'])), (False, 1))
        i = [x[1]['name'] for x in us].index('objc_vers')        # a hole that is not the open range
        w = list(us)
        w[i] = (us[i][0], dict(us[i][1], hole=['0xf00fa390', '0xf00fa43c']), *us[i][2:])
        self.assertFalse(T.rest_check(c, w, S, bd, bn)['ok'])

    def test_lines_1079(self):                                   # plan 1079 (D409): one unit more on the stage of the base
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1079-adopt.json')
        us = T.units(c)
        r, e = T.lines_now(c, us)
        self.assertEqual((len(us), len(r), len(e), len(T.known_bss(c)), c['stage'] == c['base']['stage'], c['new_gate']), (1, 806, 404, 60, True, None))
        self.assertEqual([x.replace('V1079__', 'V1077__') for x in r[:804]], T.base_lines(c)[0])
        self.assertTrue(r[-1].endswith(' -c src/src/bsd/dev/sparc/PCKeymap.c -o stage/V1079__M6__PCKeymap.o') and e[-1].split()[1] == 'V1079__M6__PCKeymap.o')
        for s, k in (('OBJECT_MATCH', 'OBJECT_MATCH'), ('OBJECT_MATCH, COMMON allocation unverified', 'OBJECT_MATCH'), ('OBJECT_MATCH (copy, place by the open range)',) * 2, ('OBJECT_MATCH (copy', 'OBJECT_MATCH (copy')):
            self.assertEqual(T.grade_key(s), k)
        self.assertNotIn('OBJECT_MATCH (copy', T.GRADE)

    def test_rest_through(self):                                 # plan 1079: the survey of the objects before the base run, through the record of that run
        import json
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1079-adopt.json')
        us, bd = T.units(c), T.R + 'm3p1077-cc/out/'
        bn = [x.split()[1] for x in T.base_lines(c)[1]]
        with open(c['base']['record'][0]) as f:
            prev = json.load(f)
        S = {'units': {'PCKeymap': dict(text=None, bytes=0, data=['__TEXT,__const', '0xf00f9218', 858])}}
        v = T.rest_check(c, us, S, bd, bn, prev)
        self.assertEqual((v['ok'], v['overlap'], v['units']['PCKeymap']['copy_of'], v['units']['PCKeymap']['hole']), (True, [], ['V1073__M6__EventSrcPCKeyboard.o'], ['0xf00f9214', '0xf00f9578']))
        self.assertFalse(T.rest_check(c, us, S, bd, bn)['ok'])                                                      # the survey is not of these objects
        self.assertFalse(T.rest_check(c, us, S, bd, bn[1:], prev)['ok'])
        self.assertFalse(T.rest_check(dict(c, rest=[c['rest'][0], '0' * 64]), us, S, bd, bn, prev)['ok'])
        for path, x in ((('summary', 'accepted'), False), (('summary', 'cohort_ok'), False), (('summary', 'rest_ok'), False), (('summary', 'rest', 'same_objects'), False), (('summary', 'rest', 'record'), 'x'), (('inputs', c['rest'][0]), 'x')):
            p = copy.deepcopy(prev)
            q = p
            for k in path[:-1]:
                q = q[k]
            self.assertNotEqual(q[path[-1]], x)
            q[path[-1]] = x
            self.assertFalse(T.rest_check(c, us, S, bd, bn, p)['ok'], path)
        p = copy.deepcopy(prev)                                  # a unit of the base run already there
        p['summary']['rest']['units']['memcpy'].update(place='0xf00f9500', size=84)
        v = T.rest_check(c, us, S, bd, bn, p)
        self.assertEqual((v['ok'], len(v['overlap'])), (False, 1))
        for a in (['0xf00f8e90', '0xf00f91ec'], ['0xf00f9218', '0xf00f9572']):                                      # not a section of a surveyed object
            w = [(us[0][0], dict(us[0][1], copy_of=a), *us[0][2:])]
            self.assertFalse(T.rest_check(c, w, S, bd, bn, prev)['ok'], a)

    def test_same_stage(self):                                   # plan 1079: a stage, gates or a base run that are not those of the base record
        import contextlib, io, json, tempfile
        path = '10_tools/reconstruction/m6_sparc_specs/1079-adopt.json'
        c = T.load(path)
        self.assertTrue(os.path.isdir(T.R + c['run'] + '/out/_log'))
        b = c['base']
        with tempfile.TemporaryDirectory(dir='scratch') as d:
            def go(n, k):
                with contextlib.redirect_stdout(io.StringIO()):
                    ok = T.cmd_compare(k, path, '%s/%d.json' % (d, n))
                with open('%s/%d.json' % (d, n)) as f:
                    return ok, json.load(f)['summary']
            ok, s = go(0, c)
            self.assertEqual((ok, s['base_ok'], s['units']['PCKeymap']['grade']), (True, True, 'OBJECT_MATCH (copy, place by the open range)'))
            for n, (k, w) in enumerate(((dict(c, new_gate='sparc1077'), 'base_ok'), (dict(c, base=dict(b, gates='08_build/artifacts/m3p1073/gates/gates.json')), 'gates_ok'),       # those gates are an input of the base record too: their plan tells
                                        (dict(c, expect=dict(c['expect'], modules_before={'OBJECT_MATCH': 73})), 'base_ok'))):
                ok, s = go(n + 1, k)
                self.assertEqual((ok, [x for x in s if x.endswith('_ok') and not s[x]]), (False, [w]), n)

    def test_lines_1086(self):                                   # plan 1086 (D413): two units more, three base lines whose objects grow
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1086-adopt.json')
        us = T.units(c)
        r, e = T.lines_now(c, us)
        self.assertEqual(([x[1]['name'] for x in us], len(r), len(e), len(T.known_bss(c))), (['ioconf', 'keytables'], 810, 406, 60))
        self.assertEqual([x.replace('V1086__', 'V1079__') for x in r[:806]], T.base_lines(c)[0])

    def test_rest_1086(self):                                    # plan 1086: the chain of records, one open range filled by two units, the new parts of grown objects
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1086-adopt.json')
        us, bd = T.units(c), T.R + 'm3p1079-cc/out/'
        bn = [x.split()[1] for x in T.base_lines(c)[1]]
        D, K, B = '__DATA,__data', '__TEXT,__const', '__DATA,__bss'
        S = {'units': {'ioconf': dict(text=None, bytes=0, data=[D, '0xf011d2a0', 112]), 'keytables': dict(text=None, bytes=0, data=[D, '0xf011d310', 2562])}}
        sp = [('locore', D, 0xf00fe000, 51098), ('locore', B, 0xf012f1f8, 4), ('midasm', D, 0xf01128b8, 84), ('sparcfb', K, 0xf00f9c60, 1024)]
        go = lambda k=c, w=us, s=S, n=bn, p=sp: T.rest_check(k, w, s, bd, n, None, p)
        v = go()
        self.assertEqual((v['ok'], v['same_objects'], len(v['units']), v['overlap'], len(v['through'])), (True, True, 6, [], 2))
        self.assertFalse(go(n=bn[1:])['ok'])
        r = c['rest_through']
        for z in ([r[1]], [r[0]], r[::-1], [r[0], [r[1][0], '0' * 64]]):                                            # a record missing, another order, another hash
            self.assertFalse(go(k=dict(c, rest_through=z))['ok'], z)
        i = [x[1]['name'] for x in us].index('keytables')                                                           # the two holes leave a gap
        w = list(us)
        w[i] = (us[i][0], dict(us[i][1], hole=['0xf011d314', us[i][1]['hole'][1]]), *us[i][2:])
        self.assertFalse(go(w=w)['ok'])
        for q in (('x', K, 0xf00f9218, 16), ('x', D, 0xf00fe000 - 4, 8), ('x', D, 0xf011d2a0, 4), ('x', K, 0xf00f9c60, 1024), ('x', B, 0xf012f1f8, 0)):       # in PCKeymap.c, over an edge, in ioconf, twice, empty
            self.assertFalse(go(p=sp + [q])['ok'], q)

    def test_lines_1093(self):                                   # plan 1093 (D414): the base lines and four more
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1093-adopt.json')
        us = T.units(c)
        r, e = T.lines_now(c, us)
        k = T.known_bss(c)
        self.assertEqual(([x[4] for x in us], len(r), len(e), len(k)), (['V1093__M6__esp.o', 'V1093__M6__scsi_subr.o'], 814, 408, 61))
        self.assertEqual([x.replace('V1093__', 'V1090__') for x in r[:810]], T.base_lines(c)[0])

    def test_rest_1093(self):                                    # plan 1093: the record of plan 1090 (replaced objects) in the chain, the two last open ranges of __text
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1093-adopt.json')
        bd = T.R + 'm3p1090-cc/out/'
        bn = [x.split()[1] for x in T.base_lines(c)[1]]
        us = T.units(c)
        good = {'esp': dict(text='0xf00b374c', bytes=18704), 'scsi_subr': dict(text='0xf00b8f08', bytes=1428)}
        go = lambda k=c, n=bn, u=good: T.rest_check(k, us, {'units': u}, bd, n)
        v = go()
        self.assertEqual((v['ok'], v['same_objects'], len(v['through']), v['overlap']), (True, True, 4, []))
        self.assertEqual([[int(z, 16) for z in x['hole']] for x in v['units'].values()], [[0xf00b374c, 0xf00b805c], [0xf00b8f08, 0xf00b949c]])
        r = c['rest_through']
        for z in (r[:3], r[1:], r[:2] + [r[3], r[2]], r[:3] + [[r[3][0], '0' * 64]]):
            self.assertFalse(go(k=dict(c, rest_through=z))['ok'], z)
        self.assertFalse(go(n=bn[1:])['ok'])
        for q in (dict(text='0xf00b3750', bytes=18704), dict(text='0xf00b374c', bytes=18708), dict(text='0xf00b8f08', bytes=1428), dict(text='0xf000ed4c', bytes=3944)):      # over the edge twice, on the other unit, where kern_prot.c is
            self.assertFalse(go(u=dict(good, esp=q))['ok'], q)

    def test_lines_1090(self):                                   # plan 1090 (D413): no unit more, two base lines whose held objects are replaced
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1090-adopt.json')
        r, e = T.lines_now(c, T.units(c))
        k = T.known_bss(c)
        self.assertEqual((T.units(c), len(r), len(e), len(k), [x for x in k if 'locore' in x[2]]), ([], 810, 406, 61, [(0xf012f1f8, 0xf012f1fc, 'V1086__S4_003__locore.o')]))
        self.assertEqual([x.replace('V1090__', 'V1086__') for x in r], T.base_lines(c)[0])

    def test_rest_1090(self):                                    # plan 1090: the record of plan 1086 in the chain (its grown objects are no new ones), the places of the replaced objects
        import json
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1090-adopt.json')
        bd = T.R + 'm3p1086-cc/out/'
        bn = [x.split()[1] for x in T.base_lines(c)[1]]
        X = '__TEXT,__text'
        sp = [('k', X, 0xf000ed4c, 3944), ('i', X, 0xf0033480, 5072), ('i', '__DATA,__data', 0xf010c870, 13)]
        go = lambda k=c, n=bn, p=sp: T.rest_check(k, [], {'units': {}}, bd, n, None, p)
        v = go()
        self.assertEqual((v['ok'], v['same_objects'], len(v['units']), v['overlap'], len(v['through'])), (True, True, 3, [], 3))
        r = c['rest_through']
        for z in (r[:2], r[1:], [r[0], r[2], r[1]], r[:2] + [[r[2][0], '0' * 64]]):
            self.assertFalse(go(k=dict(c, rest_through=z))['ok'], z)
        self.assertFalse(go(n=bn[1:])['ok'])
        for q in (('x', X, 0xf000ed4c, 4), ('x', X, 0xf000fcb0, 8), ('x', '__DATA,__data', 0xf010c86c, 13), ('x', '__DATA,__data', 0xf00fe000, 8)):       # twice, over the edge, the data alone in a wrong place, in locore.s
            self.assertFalse(go(p=sp + [q])['ok'], q)
        with open(r[2][0]) as f:
            z = json.load(f)['summary']
        self.assertEqual(len(T.span_names(z)), 4)
        for path, x in ((('grown', 'V1079__S4_004__midasm.o', 'placements', '__DATA,__data'), '0xf01128bc'), (('grown', 'V1079__S4_004__midasm.o', 'growth', 'added', '__DATA,__data'), 80)):
            p = copy.deepcopy(z)
            q = p
            for k in path[:-1]:
                q = q[k]
            q[path[-1]] = x
            with self.assertRaises(AssertionError):
                T.span_names(p)

    def test_replaced(self):                                     # plan 1090: the conditions on a replaced object, and what must fail them
        import json, tempfile
        c = T.load('10_tools/reconstruction/m6_sparc_specs/1090-adopt.json')
        recs = {q['record']: json.load(open(q['record'])) for q in c['probes']}
        runs = T.lines_now(c)[0]
        with open(c['stage'] + '.manifest.json') as f:
            man = {e[0]: e[2] for e in json.load(f)['files']}
        ctx = T.T.context()
        go = lambda k: T.replaced_judge(k, *ctx, man, runs, recs)
        res, spans, logs = go(c)
        self.assertEqual(([v['ok'] for v in res.values()], [(q, a, n) for _, q, a, n in sorted(spans, key=lambda x: x[2])], len(logs)),
                         ([True, True], [('__TEXT,__text', 0xf000ed4c, 3944), ('__TEXT,__text', 0xf0033480, 5072), ('__DATA,__data', 0xf010c870, 13)], 2))
        kp, ip = list(c['replaced'])
        for bad in ({kp: 'ip_output', ip: 'kern_prot'}, {'V1086__L2_334__kern_proc.o': 'kern_prot'}):              # the wrong unit; an object that was placed before
            self.assertFalse(any(v['ok'] for v in go(dict(c, replaced=bad))[0].values()), bad)
        for bad in ({kp: 'kern_prot', ip: 'kern_prot'}, {kp: 'none'}, {'V1086__none.o': 'kern_prot'}):              # a unit twice, no such unit, no such object
            with self.assertRaises(AssertionError):
                go(dict(c, replaced=bad))
        with self.assertRaises(AssertionError):
            go(dict(c, grown={kp: 'kern_prot'}))
        r = copy.deepcopy(recs)
        for v in r.values():
            v['units']['kern_prot']['object_sha256'] = '0' * 64
        self.assertEqual([v['ok'] for v in T.replaced_judge(c, *ctx, man, runs, r)[0].values()], [False, True])
        with open(c['rest'][0]) as f:
            survey = json.load(f)
        self.assertEqual([T.held_in(survey, x)[1] for x in (kp, ip, 'V1086__L2_334__kern_proc.o', 'V1086__none.o')], [True, True, False, False])
        w = lambda n, s=b'x': (b"src/a.c: In function `f':\nsrc/a.c:%d: warning: %s\n" % (n, s), b'')
        self.assertEqual([T.warnings_only(w(1), y) for y in (w(1), w(22), w(1, b'y'), (w(1)[0], b'z'), (w(1)[0] * 2, b''))], [True, True, False, False, False])
        p = T.R + 'm3p1090-cc/out/V1090__L2_153__kern_prot.o'
        z, o = T.rb(p), T.macho_obj.parse(T.rb(p))
        self.assertIn(b'_setgroups\0', z)
        with tempfile.TemporaryDirectory(dir='scratch') as d:                                                       # one name changed, the number of names the same
            with open(d + '/a.o', 'wb') as f:
                f.write(z.replace(b'_setgroups\0', b'_setgroupz\0'))
            self.assertNotEqual(T.names_of(d + '/a.o'), T.names_of(p))

    def test_growth(self):                                       # plan 1086: what a grown object may change
        import tempfile
        b, p = T.R + 'm3p1079-cc/out/V1079__', T.R + 'm6p1086-sparc-p01/out/P1086p01__'
        D, K, B = '__DATA,__data', '__TEXT,__const', '__DATA,__bss'
        pairs = {'locore': (b + 'S4_003__locore.o', p + 'locore.o'), 'midasm': (b + 'S4_004__midasm.o', p + 'midasm.o'), 'sparcfb': (b + 'M6__sparcfb.o', p + 'sparcfb.o')}
        want = {'locore': ({}, {D: 51098, B: 4}, []), 'midasm': ({}, {D: 84}, ['_sun4m_ebe_handler', '_sun4m_l15_async_fault', '_sun4m_memerr_init']), 'sparcfb': ({K: [36, 1060]}, {}, [])}
        for n, (old, new) in pairs.items():
            v = T.growth(new, old)
            self.assertEqual((v['grown'], v['added'], v['problems'], v['undefined_more']), (want[n][0], want[n][1], [], want[n][2]), n)
        old, new = pairs['sparcfb']
        self.assertEqual(T.growth(old, old)['problems'], ['nothing more'])
        self.assertTrue(T.growth(old, new)['problems'])                                                            # smaller
        self.assertTrue(T.growth(pairs['midasm'][1], pairs['locore'][0])['problems'])
        z = T.rb(new)
        o = T.macho_obj.parse(z)
        s = {q['segname'] + ',' + q['sectname']: q for q in o['sections']}
        rel = {r['address'] + k for r in s['__TEXT,__text']['relocs'] for k in range(4)}
        free = [k for k in range(s['__TEXT,__text']['size']) if k not in rel][0]
        with tempfile.TemporaryDirectory(dir='scratch') as d:
            for n, (k, at, bad) in enumerate(((K, 1059, ['old part of ' + K]), (K, 0, []), ('__TEXT,__text', free, ['bytes of __TEXT,__text']))):
                w = bytearray(z)
                w[s[k]['offset'] + at] ^= 1
                with open('%s/%d.o' % (d, n), 'wb') as f:
                    f.write(w)
                self.assertEqual(T.growth('%s/%d.o' % (d, n), old)['problems'], bad, (k, at))

    def test_pre1093(self):
        import json, pre1093_tree as PB
        with open(PB.TABLE, encoding='utf-8') as f:
            J = json.load(f)
        self.assertEqual((J['plan'], [len(J[k]) for k in ('files', 'provenance_rows', 'provenance_changed', 'modifications_rows', 'changed')]), (1093, [2, 2, 0, 2, 0]))
        if not os.path.exists(J['files'][0]):
            self.skipTest('a restored tree')
        for p, ch in {PB.PROV: [(r + '\n', '') for r in J['provenance_rows']], PB.MODS: [(r + '\n', '') for r in J['modifications_rows']]}.items():
            with open(p, encoding='utf-8', newline='') as f:
                self.assertEqual(PB.shab(PB.undo(f.read(), ch).encode('utf-8')), J['documents'][p])

    def test_pre1090(self):
        import json, pre1090_tree as PA
        with open(PA.TABLE, encoding='utf-8') as f:
            J = json.load(f)
        with open('10_tools/reconstruction/pre1093.json', encoding='utf-8') as f:
            if json.load(f)['modifications_rows'][0] in open(PA.MODS, encoding='utf-8').read():
                self.skipTest('the tree after plan 1093: run it in the tree of pre1093_tree.py')
        self.assertEqual((J['plan'], [len(J[k]) for k in ('files', 'provenance_rows', 'provenance_changed', 'modifications_rows', 'changed')]), (1090, [2, 2, 0, 2, 0]))
        if not os.path.exists(J['files'][0]):
            self.skipTest('a restored tree')
        for p, ch in {PA.PROV: [(r + '\n', '') for r in J['provenance_rows']], PA.MODS: [(r + '\n', '') for r in J['modifications_rows']]}.items():
            with open(p, encoding='utf-8', newline='') as f:
                self.assertEqual(PA.shab(PA.undo(f.read(), ch).encode('utf-8')), J['documents'][p])

    def test_pre1086(self):
        import json, pre1086_tree as P9
        with open(P9.TABLE, encoding='utf-8') as f:
            J = json.load(f)
        with open('10_tools/reconstruction/pre1090.json', encoding='utf-8') as f:
            if json.load(f)['modifications_rows'][0] in open(P9.MODS, encoding='utf-8').read():
                self.skipTest('the tree after plan 1090: run it in the tree of pre1090_tree.py')
        self.assertEqual((J['plan'], [len(J[k]) for k in ('files', 'provenance_rows', 'provenance_changed', 'modifications_rows', 'changed')]), (1086, [2, 2, 3, 5, 3]))
        if not os.path.exists(J['files'][0]):
            self.skipTest('a restored tree')
        for h in J['changed']:
            with open(h['file'], encoding='utf-8', newline='') as f:
                t = f.read()
            self.assertEqual((P9.shab(t.encode('utf-8')), P9.shab(P9.undo_lines(t, h['lines']).encode('utf-8'))), (h['after'], h['before']))
        U = {P9.PROV: [(r + '\n', '') for r in J['provenance_rows']] + [(n + '\n', o + '\n') for n, o in J['provenance_changed']], P9.MODS: [(r + '\n', '') for r in J['modifications_rows']]}
        for p, ch in U.items():
            with open(p, encoding='utf-8', newline='') as f:
                self.assertEqual(P9.shab(P9.undo(f.read(), ch).encode('utf-8')), J['documents'][p])

    def test_pre1081(self):
        import json, pre1081_tree as P8
        with open(P8.TABLE, encoding='utf-8') as f:
            J = json.load(f)
        self.assertEqual((J['plan'], [len(J[k]) for k in ('files', 'provenance_rows', 'provenance_changed', 'modifications_rows', 'changed')]), (1081, [0, 0, 2, 2, 1]))
        h = J['changed'][0]
        with open(h['file'], encoding='utf-8', newline='') as f:
            t = f.read()
        if P8.shab(t.encode('utf-8')) == h['before']:
            self.skipTest('a restored tree')
        with open('10_tools/reconstruction/pre1086.json', encoding='utf-8') as f:
            if json.load(f)['modifications_rows'][0] in open(P8.MODS, encoding='utf-8').read():
                self.skipTest('the tree after plan 1086: run it in the tree of pre1086_tree.py')
        self.assertEqual((P8.shab(t.encode('utf-8')), P8.shab(P8.undo_lines(t, h['lines']).encode('utf-8'))), (h['after'], h['before']))
        U = {P8.PROV: [(n + '\n', o + '\n') for n, o in J['provenance_changed']], P8.MODS: [(r + '\n', '') for r in J['modifications_rows']]}
        for p, ch in U.items():
            with open(p, encoding='utf-8', newline='') as f:
                self.assertEqual(P8.shab(P8.undo(f.read(), ch).encode('utf-8')), J['documents'][p])

    def test_pre1077(self):
        import json, pre1077_tree as P7
        with open(P7.TABLE, encoding='utf-8') as f:
            J = json.load(f)
        self.assertEqual((J['plan'], [len(J[k]) for k in ('files', 'provenance_rows', 'provenance_changed', 'modifications_rows', 'changed')]), (1077, [4, 4, 0, 4, 0]))
        if not os.path.exists(J['files'][0]):
            self.skipTest('a restored tree')
        with open('10_tools/reconstruction/pre1081.json', encoding='utf-8') as f:
            if json.load(f)['modifications_rows'][0] in open(P7.MODS, encoding='utf-8').read():
                self.skipTest('the tree after plan 1081: run it in the tree of pre1081_tree.py')
        U = {P7.PROV: [(r + '\n', '') for r in J['provenance_rows']], P7.MODS: [(r + '\n', '') for r in J['modifications_rows']]}
        for p, ch in U.items():
            with open(p, encoding='utf-8', newline='') as f:
                self.assertEqual(P7.shab(P7.undo(f.read(), ch).encode('utf-8')), J['documents'][p])

    def test_pre1074(self):
        import json, pre1074_tree as P4
        with open(P4.TABLE, encoding='utf-8') as f:
            J = json.load(f)
        self.assertEqual((J['plan'], [len(J[k]) for k in ('files', 'provenance_rows', 'provenance_changed', 'modifications_rows', 'changed')]), (1074, [0, 0, 1, 1, 1]))
        h = J['changed'][0]
        with open(h['file'], encoding='utf-8', newline='') as f:
            t = f.read()
        if P4.shab(t.encode('utf-8')) == h['before']:
            self.skipTest('a restored tree')
        with open('10_tools/reconstruction/pre1077.json', encoding='utf-8') as f:
            if os.path.exists(json.load(f)['files'][0]):
                self.skipTest('the tree after plan 1077: run it in the tree of pre1077_tree.py')
        self.assertEqual((P4.shab(t.encode('utf-8')), P4.shab(P4.undo_lines(t, h['lines']).encode('utf-8'))), (h['after'], h['before']))
        U = {P4.PROV: [(n + '\n', o + '\n') for n, o in J['provenance_changed']], P4.MODS: [(r + '\n', '') for r in J['modifications_rows']]}
        for p, ch in U.items():
            with open(p, encoding='utf-8', newline='') as f:
                self.assertEqual(P4.shab(P4.undo(f.read(), ch).encode('utf-8')), J['documents'][p])

    def test_pre1073(self):
        import json, pre1073_tree as P3
        with open(P3.TABLE, encoding='utf-8') as f:
            J = json.load(f)
        self.assertEqual((J['plan'], [len(J[k]) for k in ('files', 'provenance_rows', 'provenance_changed', 'modifications_rows', 'changed')]), (1073, [26, 26, 3, 29, 3]))
        if not os.path.exists(J['files'][0]):
            self.skipTest('a restored tree')
        with open('10_tools/reconstruction/pre1074.json', encoding='utf-8') as f:
            if J['documents'] and json.load(f)['modifications_rows'][0] in open(P3.MODS, encoding='utf-8').read():
                self.skipTest('the tree after plan 1074: run it in the tree of pre1074_tree.py')
        U = {P3.PROV: [(r + '\n', '') for r in J['provenance_rows']] + [(n + '\n', o + '\n') for n, o in J['provenance_changed']], P3.MODS: [(r + '\n', '') for r in J['modifications_rows']]}
        for p, ch in U.items():
            with open(p, encoding='utf-8', newline='') as f:
                self.assertEqual(P3.shab(P3.undo(f.read(), ch).encode('utf-8')), J['documents'][p])

    def test_pre1071(self):
        import json, pre1071_tree as P1
        with open(P1.TABLE, encoding='utf-8') as f:
            J = json.load(f)
        self.assertEqual((J['plan'], [len(J[k]) for k in ('files', 'provenance_rows', 'provenance_changed', 'modifications_rows')]), (1071, [2, 2, 1, 3]))
        h = J['header']
        if J['files'][0] not in open(P1.PROV, encoding='utf-8').read() and not os.path.exists(J['files'][0]):
            self.skipTest('a restored tree')
        with open('10_tools/reconstruction/pre1073.json', encoding='utf-8') as f:
            if os.path.exists(json.load(f)['files'][0]):
                self.skipTest('the tree after plan 1073: run it in the tree of pre1073_tree.py')
        U = {P1.PROV: [(r + '\n', '') for r in J['provenance_rows']] + [(n + '\n', o + '\n') for n, o in J['provenance_changed']], P1.MODS: [(r + '\n', '') for r in J['modifications_rows']]}
        for p, ch in U.items():
            with open(p, encoding='utf-8', newline='') as f:
                self.assertEqual(P1.shab(P1.undo(f.read(), ch).encode('utf-8')), J['documents'][p])
        with open(h['file'], encoding='utf-8', newline='') as f:
            t = f.read()
        self.assertEqual((P1.shab(t.encode('utf-8')), P1.shab(P1.undo_lines(t, h['lines']).encode('utf-8'))), (h['after'], h['before']))
        self.assertEqual(P1.undo_lines('a\nX\nY\nd', [[1, 3, ['b']]]), 'a\nb\nd')

    def test_undo(self):
        self.assertEqual(PT.undo('a new b', [('new', 'old')]), 'a old b')
        for t in ('nothing', 'new new'):
            with self.assertRaises(AssertionError):
                PT.undo(t, [('new', 'old')])


if __name__ == '__main__':
    unittest.main()
