"""tests of m7_sparc_survey.py (plan 1094): the rules on small cases, and that a wrong order or a dropped rule is seen.  python3 -m unittest test_m7_sparc_survey"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7_sparc_survey as S


class Small(unittest.TestCase):
    def test_strings(self):
        self.assertEqual(S.strings_of(b'ab\0\0\0cd\0'), [(0, b'ab'), (3, b''), (4, b''), (5, b'cd')])
        self.assertEqual(S.strings_of(b''), [])
        self.assertRaises(ValueError, S.strings_of, b'ab')

    def test_up(self):
        self.assertEqual([S.up(v, 8) for v in (0, 1, 8, 9)], [0, 8, 8, 16])

    def fake(self, *ext):
        o = S.Obj.__new__(S.Obj)
        o.ext = [dict(name=n, kind='COMMON' if v else 'UNDF', value=v) for n, v in ext]
        return o

    def test_common(self):
        objs = dict(a=self.fake(('_m', 0)), b=self.fake(('_a', 8), ('_m', 24)), c=self.fake(('_z', 8)))
        W = [(0, '_m'), (24, '_a'), (32, '_z')]
        r = S.common(objs, ['a', 'b', 'c'], W, 40, set())[0]
        self.assertEqual((r['breaks_first_mention'], r['breaks_common_only'], r['need_other_mention'], r['layout_with_added_mentions']['wrong']), (0, 1, [], []))
        self.assertRaisesRegex(AssertionError, 'no answer', S.common, objs, ['b', 'a', 'c'], W, 40, set())      # no added mention can repair this order

    def test_common_added(self):
        objs = dict(a=self.fake(('_b', 8)), b=self.fake(), c=self.fake(('_a', 0), ('_c', 8)))
        r = S.common(objs, ['a', 'b', 'c'], [(0, '_b'), (8, '_c'), (16, '_a')], 24, set())
        self.assertEqual([(x['name'], x['candidates'], x['chosen']) for x in r[0]['need_other_mention']], [('_c', ['a', 'b'], 'b')])


class Kernel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.objs, cls.img = S.load(), S.Obj('mach_kernel', S.rb(S.ORIG))
        P, _ = S.places(cls.objs)
        L, _, T, slots = S.order(cls.objs, P)
        for i in range(2):
            L, _ = S.by_strings(cls.objs, L, T, slots, cls.img)
        cls.P, cls.L = P, L

    def link(self, L=None, added=S.ADDED, groups=S.GROUPS):
        L = L or self.L
        k = S.Link(self.objs, L, self.img, added, groups)
        com = {y['name']: y['value'] for y in self.img.ext}
        for o in L:
            for y in self.objs[o].ext:
                if y['kind'] == 'SECT':
                    com[y['name']] = k.target(o, self.objs[o].o['sections'][y['sect'] - 1], y['value'])
        k.relocate(lambda n: com[n])
        return {g: r for g, r in S.section_table(k).items() if r.get('differing_bytes') or not r['start_ok'] or not r['end_ok']}

    def test_all_equal(self):
        self.assertEqual(self.link(), {})

    def test_swapped_order(self):
        L = list(self.L)
        i = L.index('L2_127__subr_log')
        L[i], L[i + 1] = L[i + 1], L[i]
        self.assertIn(S.TEXT, self.link(L))

    def test_without_groups(self):
        self.assertEqual(sorted(self.link(groups=())), sorted([S.TEXT, S.DATA, S.BSS] + list(S.POINTERS)))

    def test_one_group(self):
        self.assertIn(S.POINTERS[0], self.link(groups=S.GROUPS[:1]))
        self.assertIn(S.POINTERS[0], self.link(groups=S.GROUPS[1:]))

    def test_without_fill(self):
        self.assertIn(S.BSS, self.link(added=()))


if __name__ == '__main__':
    unittest.main()
