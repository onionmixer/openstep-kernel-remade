#!/usr/bin/env python3
"""tests of m6_sparc_adopt.py and pre1062_tree.py (plan 1062)."""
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

    def test_undo(self):
        self.assertEqual(PT.undo('a new b', [('new', 'old')]), 'a old b')
        for t in ('nothing', 'new new'):
            with self.assertRaises(AssertionError):
                PT.undo(t, [('new', 'old')])


if __name__ == '__main__':
    unittest.main()
