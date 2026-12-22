"""tests of m7_sparc_link.py (plan 1095): the command list, the test sources and the comparison.  python3 -m unittest test_m7_sparc_link"""
import os, sys, struct, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7_sparc_link as K
import m7_sparc_survey as S
import macho_obj


class Link(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.J, cls.w = K.survey(), S.rb(S.ORIG)

    def test_sources(self):
        q = K.sources(self.J)
        self.assertEqual(sum(t.count('.comm') for t in q.values()), 86)      # 85 names without a size, and _type5kbd_owner
        self.assertEqual(q['x_rest'].count('_DVMA'), 2)
        self.assertTrue(all(t.startswith('! plan 1095, test only') and t.isascii() for t in q.values()))

    def test_orders(self):
        L = self.J['order']['link_order']
        g, f, e = (K.order(self.J, h) for h in ('groups', 'flat', 'late'))
        self.assertEqual((len(g), len(f), len(e)), (344, 417, 345))
        self.assertEqual([x[6:-2] for x in f if x.startswith('src/o/')], [k for k in L if k != 'L2_146__cmu_syscalls'])
        self.assertEqual([x for x in e if x.startswith('src/o/')], [('src/o/L2_146__cmu_syscalls.o' if x == 'stage/cmu_flush.o' else x) for x in g if x.startswith('src/o/') or x == 'stage/cmu_flush.o'])
        self.assertTrue(all(len(set(x)) == len(x) and x[-1] == 'stage/x_rest.o' for x in (g, f, e)))
        self.assertEqual(g.index('stage/x_fptraprp.o'), g.index('src/o/S4_014__APM.o') + 1)
        self.assertEqual(g.index('stage/x_nzs.o'), g.index('src/o/S4_024__zs_async.o') - 1)

    def test_commands(self):
        C = K.commands(self.J)
        self.assertEqual((len(C), sum(c.startswith('/bin/ld -r') for c in C), sum('-static' in c for c in C)), (23, 3, 5))

    def test_equal(self):
        r = K.compare_file(self.w, self.w)
        self.assertTrue(r['file']['equal'] and not r['head_differs'] and r['common_at_original_address'] == 552 and not any(e.get('differing_bytes') for e in r['sections'].values()))

    def changed(self, at, new):
        b = bytearray(self.w)
        b[at:at + len(new)] = new
        return K.compare_file(bytes(b), self.w)

    def test_changes_are_seen(self):
        s = {S.key(x): x for x in macho_obj.parse(self.w)['sections']}
        r = self.changed(s[S.DATA]['offset'] + 5, bytes([self.w[s[S.DATA]['offset'] + 5] ^ 1]))
        self.assertEqual((r['file']['equal'], r['sections'][S.DATA]['differing_bytes'], r['sections'][S.TEXT]['differing_bytes']), (False, 1, 0))
        r = self.changed(24, struct.pack('>I', 0))                           # header flags
        self.assertEqual(list(r['head_differs']), ['header'])
        r = self.changed(0x142000 + 8, struct.pack('>I', 1))                 # value of the first symbol
        self.assertEqual((r['symbols']['differ'], r['file']['differing_bytes'] > 0), (1, True))


if __name__ == '__main__':
    unittest.main()
