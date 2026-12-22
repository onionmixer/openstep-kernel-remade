#!/usr/bin/env python3
"""tests of m6_sparc_adopt.py, pre1062_tree.py (plan 1062) and pre1069_tree.py (plan 1069)."""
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

    def test_pre1071(self):
        import json, pre1071_tree as P1
        with open(P1.TABLE, encoding='utf-8') as f:
            J = json.load(f)
        self.assertEqual((J['plan'], [len(J[k]) for k in ('files', 'provenance_rows', 'provenance_changed', 'modifications_rows')]), (1071, [2, 2, 1, 3]))
        h = J['header']
        if J['files'][0] not in open(P1.PROV, encoding='utf-8').read() and not os.path.exists(J['files'][0]):
            self.skipTest('a restored tree')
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
