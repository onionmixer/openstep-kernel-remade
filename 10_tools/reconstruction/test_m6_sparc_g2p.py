#!/usr/bin/env python3
"""tests of m6_sparc_g2p.py (plan 1054)."""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m6_sparc_g2p as T

M = 'methods: not placed (0 methods, 0 missing, 0 ambiguous, 0 deltas, same set True)'
B = '__DATA,__bss'


def fn(verdict='MATCH', ds=None, **k):
    return dict(dict(names=['_f'], verdict=verdict, byte_differences=0, refs_differ=0, refs_unverified=[], data_sections=ds or {}), **k)


class G2P(unittest.TestCase):
    def test_manifest(self):
        m = T.manifest('01')
        self.assertEqual((len(m['files']), len(m['added'])), (968, 10))

    def test_lines(self):
        for nn, lv, no in (('01', '-O2', '-O3'), ('02', '-O3', '-O2')):
            r, e = T.lines(nn)
            self.assertEqual((len(r), len(e)), (10, 5))
            self.assertTrue(all(' -arch sparc ' in x and ' %s ' % lv in x and no not in x and 'i386 ' not in x for x in r))

    def test_net_text(self):
        t = T.rb(T.ADDED[T.NET])
        e, c = T.net_text('else'), T.net_text('cond')
        self.assertEqual((e.count(b'\telse\n'), c.count(b'return device ? '), t.count(b'\tif (device)\n')), (4, 4, 4))
        self.assertEqual(e.replace(b'\telse\n\t\treturn', b'\treturn'), t)

    def test_grade_methods(self):
        self.assertEqual(T.grade('objc0', [M], 0, 0, [fn()], [], {}, [])[0], 'OBJECT_MATCH')
        for a in (('objc', [M], 0, 0), ('objc0', [M], 1, 0), ('objc0', [M], 0, 1), ('objc0', [M, 'objc records: x'], 0, 0), ('objc0', [M, 'placement conflicts: x'], 0, 0)):
            self.assertEqual(T.grade(*(a + ([fn()], [], {}, [])))[0], 'not supported', a)

    def test_grade_bss(self):
        u, f = B + ': unverified', fn('MATCH_UNVERIFIED', {B: 'unverified'})
        self.assertEqual(T.grade('plain', [u], None, 0, [f], [B], {}, [])[0], 'text+data supported, bss unverified')
        self.assertEqual(T.grade('plain', [], None, 0, [fn()], [B], {}, [])[0], 'text+data supported, bss unverified')
        self.assertEqual(T.grade('plain', [u], None, 0, [f], [], {}, [])[0], 'not supported')
        self.assertEqual(T.grade('plain', [u], None, 0, [fn('MATCH_UNVERIFIED', {'__DATA,__data': 'unverified'})], [B], {}, [])[0], 'not supported')
        self.assertEqual(T.grade('plain', [u], None, 0, [fn('DIFF', byte_differences=1)], [B], {}, [])[0], 'not supported')

    def test_grade_common(self):
        self.assertEqual(T.grade('plain', [], None, 0, [fn()], [], {'_buf': 4}, [])[0], 'OBJECT_MATCH, COMMON allocation unverified')
        self.assertEqual(T.grade('plain', [], None, 0, [fn()], [], {}, ['stderr'])[0], 'not supported')


if __name__ == '__main__':
    unittest.main()
