"""tests of m7_sparc_build.py (plan 1097).  python3 test_m7_sparc_build.py"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7_sparc_build as B
import m7_sparc_decl as D
import m7_sparc_link as K
import m7_sparc_survey as S


class Build(unittest.TestCase):
    def test_lines(self):
        L = B.lines(D.CMD, 'V1093__', 'V1097__')
        run, exp = [l for l in L if l.startswith('RUN')], [l for l in L if l.startswith('EXPECT')]
        old = [l for l in S.rb(D.CMD).decode().split('\n') if l.startswith('RUN')]
        self.assertEqual((len(run), len(exp), L[0]), (818, 412, 'ABSROOT sparc'))
        self.assertEqual([l.replace('V1097__', 'V1093__') for l in run[:814]], old)
        self.assertFalse([l for l in L if 'src/o/' in l or '/x_' in l])             # no older object, no test object
        with self.assertRaises(AssertionError):
            B.lines(D.CMD, 'V1092__', 'V1097__')

    def test_link_is_arrangement_b(self):
        J = K.survey()
        ch = D.changed('B')
        want = [c.replace('stage/k.', 'stage/k.') for c in D.commands('B')[14:]]
        base = lambda c: [os.path.basename(x) for x in c.split()]
        self.assertEqual([base(c) for c in B.link_commands(J, '')], [base(c) for c in want])
        self.assertEqual(len(ch), 14)

    def test_same(self):
        k = '08_build/runs/m3p1093-cc/out/V1093__S4_036__kdp.o'
        b = S.rb(k)
        self.assertTrue(B.same(b, b))
        s = [x for x in B.D.macho_obj.parse(b)['sections'] if x['sectname'] == '__text'][0]
        c = bytearray(b)
        c[s['offset'] + 3] ^= 1
        self.assertFalse(B.same(b, bytes(c)))


if __name__ == '__main__':
    unittest.main()
