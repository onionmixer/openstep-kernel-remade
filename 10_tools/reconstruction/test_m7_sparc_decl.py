"""tests of m7_sparc_decl.py (plan 1096).  python3 -m unittest test_m7_sparc_decl"""
import os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7_sparc_decl as D
import m7_sparc_link as K
import m7_sparc_survey as S


class Decl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.J = K.survey()

    def text(self, v):
        return {f: (S.rb(D.STAGE + '/' + f).decode('latin-1'), D.apply(f, S.rb(D.STAGE + '/' + f).decode('latin-1'), e)) for f, e in D.edits(v).items()}

    def test_edits_are_declarations(self):
        for v in 'AB':
            for f, (a, b) in self.text(v).items():
                x, y = a.split('\n'), b.split('\n')
                gone = [l for l in x if l not in y]
                self.assertTrue(all(l.startswith('extern ') or l in ('\t.align 2', '\t.align 3') for l in gone), (f, gone))
                self.assertFalse([l for l in y if l not in x and re.search(r'\)\s*$|\breturn\b|=(?! 0xfff00000)', l)], f)

    def test_every_name_declared(self):
        need = {n for q in K.commons(self.J).values() for n, _ in q}
        for v in 'AB':
            new = ' '.join(l for a, b in self.text(v).values() for l in b.split('\n') if l not in a.split('\n'))
            self.assertFalse([n for n in need if not re.search(r'\b' + n[1:] + r'\b', new)], v)
            self.assertIn('_DVMA = 0xfff00000', new)
        self.assertEqual(sorted('_' + n + '_spurious' for n in D.SPUR), sorted(n for n in self.J['names'] if n.endswith('_spurious')))

    def test_commands(self):
        for v in 'AB':
            C = D.commands(v)
            self.assertEqual((len(C), len(D.changed(v))), (18, 14))
            self.assertFalse([c for c in C if '/x_' in c or 'cmu_flush' in c])          # no test object
            used = [x for c in C[14:17] for x in c.split() if x.endswith('.o') and not re.search('libDriver_kern|libkobjc', x)]
            self.assertEqual(sorted(os.path.basename(x)[:-2] for x in used), sorted(self.J['order']['link_order']))
        self.assertNotIn('-sectalign', D.OPT['A'])

    def test_bad_anchor(self):
        with self.assertRaises(AssertionError):
            D.apply('x', 'int a;\n', [('int b;\n', 'int c;\n')])


if __name__ == '__main__':
    unittest.main()
