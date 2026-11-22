#!/usr/bin/env python3
"""synthetic tests of the pure parts of m5_sparc_netbuf.py (plan 827)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_netbuf as N


class T(unittest.TestCase):
    def test_edit(self):
        t = '\n'.join(['x'] * 98 + ['\tm_free(m);', 'y'])
        self.assertEqual(N.edit(t).split('\n')[98], '\tm_freem(m);')
        with self.assertRaises(AssertionError):
            N.edit('\n'.join(['x'] * 98 + ['\tm_freem(m);']))
        with self.assertRaises(AssertionError):                       # not unique
            N.edit('\n'.join(['\tm_free(m);'] * 99))

    def test_deps(self):
        self.assertEqual(N.deps_of('netbuf.o: src/src/a.c src/src/b.h \\\n  src/generated/c.h\n'), ['generated/c.h', 'src/a.c', 'src/b.h'])

    def test_diff_relocs(self):
        a = [(176, '_m_freem', 5, 2, True, True, False, None), (208, '_m_free', 5, 2, True, True, False, None)]
        b = [(176, '_m_freem', 5, 2, True, True, False, None), (208, '_m_freem', 5, 2, True, True, False, None)]
        self.assertEqual(N.diff_relocs(a, b), [(1, a[1], b[1])])

    def test_recount(self):                                        # plan 828
        rows = [dict(output='a', verdict='OBJECT_MATCH'), dict(output='b', verdict='NOT_MATCH'), dict(output='c', verdict='NOT_MATCH')]
        self.assertEqual(N.recount(rows, [{'b': ['NOT_MATCH', 'OBJECT_MATCH']}], 'c', 'OBJECT_MATCH'), (2, 3))
        self.assertEqual(N.recount(rows, [], 'c', 'NOT_MATCH'), (1, 1))
        with self.assertRaises(AssertionError):
            N.recount(rows, [{'x': ['NOT_MATCH', 'OBJECT_MATCH']}], 'c', 'OBJECT_MATCH')


if __name__ == '__main__':
    unittest.main()
