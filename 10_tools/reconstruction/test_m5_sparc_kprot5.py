#!/usr/bin/env python3
"""tests of m5_sparc_kprot5.py (plan 918): variant texts (the same on every architecture, no arms, = the SPARC side of the earlier
probe files), warning lines, expected stderr, compatibility and finalize branches."""
import os, sys, unittest, copy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, '..', '..'))
import m5_sparc_kprot5 as V
import m5_sparc_kprot3 as K3
import m5_sparc_kprot4 as K4

with open(V.MAIN, encoding='latin1') as _f:
    MAIN = _f.read()


def earlier_view(path, tag):
    """the SPARC side of an earlier probe stage file (arms kept, #else sides and marker lines dropped)."""
    out, mode = [], None
    for l in open(path, encoding='latin1').read().split('\n'):
        if tag in l:
            mode = {'#if': 'arm', '#el': 'else', '#en': None}[l[:3]]
            continue
        if mode != 'else':
            out.append(l)
    return '\n'.join(out)


class T918(unittest.TestCase):
    def test_texts_same_on_every_arch_and_no_arms(self):
        for v in V.VIDS if hasattr(V, 'VIDS') else V.VARIANTS918:
            t = [V.variant_text(MAIN, v, a) for a in ('sparc', 'm68k', 'x86')]
            self.assertTrue(t[0] == t[1] == t[2], v)
            self.assertNotIn('sparc', t[0])
            self.assertNotIn('plan 91', t[0])
        self.assertEqual(V.variant_text(MAIN, 'k00'), MAIN)

    def test_equal_to_earlier_sparc_sides(self):
        self.assertEqual(V.variant_text(MAIN, 'k02'), earlier_view('08_build/runs/tools/m5p916-s03-stage/' + V.SRC, 'plan 916 (SPARC)'))
        self.assertEqual(V.variant_text(MAIN, 'k03'), earlier_view('08_build/runs/tools/m5p917-u01-stage/' + V.SRC, 'plan 917 (SPARC)'))
        self.assertEqual(V.variant_text(MAIN, 'k04'), earlier_view('08_build/runs/tools/m5p917-u02-stage/' + V.SRC, 'plan 917 (SPARC)'))
        self.assertEqual(V.variant_text(MAIN, 'k01'), earlier_view('08_build/runs/tools/m5p902-k03-stage/' + V.SRC, 'plan 902 (SPARC)').replace(
            '\t\tsvuid = ruid = uid;', '\t\truid = svuid = uid;').replace('\t\tsvgid = rgid = gid;', '\t\trgid = svgid = gid;'))

    def test_warn_lines(self):
        self.assertEqual({v: V.warn_line(v, a) for v in V.VARIANTS918 for a in ('sparc',)}, {'k00': 511, 'k01': 509, 'k02': 515, 'k03': 515, 'k04': 515})
        for a in ('m68k', 'x86'):
            self.assertEqual([V.warn_line(v, a) for v in V.VARIANTS918], [511, 509, 515, 515, 515])

    def test_expected_stderr(self):
        with open('08_build/runs/s6ln-g1a/out/_log/305.err') as f:
            e = f.read()
        self.assertEqual(V.expected_stderr(e, 515), e.replace('kern_prot.c:511:', 'kern_prot.c:515:'))
        with self.assertRaises(AssertionError):
            V.expected_stderr(e + 'src/src/bsd/kern/kern_prot.c:3: warning: x\n', 515)

    def test_compatibility(self):
        self.assertEqual(V.compatibility(True, 'preserved', 'preserved'), 'compatible')
        self.assertEqual(V.compatibility(True, 'kept', 'preserved'), 'compatible')
        self.assertEqual(V.compatibility(True, 'conflict', 'preserved'), 'incompatible')
        self.assertEqual(V.compatibility(True, 'preserved', 'changed'), 'incompatible')
        self.assertEqual(V.compatibility(True, 'inconclusive', 'preserved'), 'inconclusive')
        self.assertEqual(V.compatibility(False, 'preserved', 'preserved'), 'invalid')

    def test_finalize(self):
        e = open('08_build/runs/s6ln-g1a/out/_log/305.err').read()
        ctrl = {a: dict(stderr=e, ok=True) for a in ('sparc', 'm68k', 'x86')}
        def rec(x86, m68k, shift=True):
            res = {a: dict(stderr=e.replace(':511:', ':515:') if shift else e, object=V.EARLIER['k03']) for a in ('sparc', 'm68k', 'x86')}
            res['x86']['verdict'], res['m68k']['verdict'] = x86, m68k
            return dict(controls=copy.deepcopy(ctrl), variants={'k03': dict(results=res)}, summary=dict(variants={'k03': {}}))
        f = V.finalize(rec('kept', 'preserved'), True)
        self.assertEqual(f['variants']['k03']['compatibility'], 'compatible')
        self.assertTrue(f['variants']['k03']['results']['sparc']['equal_to_earlier_probe'])
        self.assertEqual(f['summary']['compatible'], ['k03'])
        self.assertEqual(V.finalize(rec('kept', 'preserved', shift=False), True)['variants']['k03']['compatibility'], 'invalid')
        self.assertEqual(V.finalize(rec('kept', 'preserved'), False)['variants']['k03']['compatibility'], 'invalid')
        self.assertEqual(V.finalize(rec('conflict', 'preserved'), True)['variants']['k03']['compatibility'], 'incompatible')
        r = rec('kept', 'preserved'); r['controls']['m68k']['ok'] = False
        self.assertEqual(V.finalize(r, True)['variants']['k03']['compatibility'], 'invalid')


if __name__ == '__main__':
    unittest.main()
