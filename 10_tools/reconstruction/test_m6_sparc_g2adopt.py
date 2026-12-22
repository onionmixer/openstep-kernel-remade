#!/usr/bin/env python3
"""tests of m6_sparc_g2adopt.py and pre1055_tree.py (plan 1055)."""
import os, sys, json, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m6_sparc_g2adopt as G
import pre1055_tree as T


class G2A(unittest.TestCase):
    def setUp(self):
        os.chdir(G.ROOT)

    def test_lines(self):
        r, e = G.lines_now()
        b = G.split(*G.BASE_CMD)[0]
        self.assertEqual((len(r), len(e)), (640, 321))
        self.assertEqual([i for i in range(630) if r[i].replace(G.PREFIX, G.BASE_PREFIX) != b[i]], list(range(624, 630)))
        self.assertTrue(all(' -O3 ' in x and ' -O2 ' not in x for x in r[624:]))
        self.assertFalse([x for x in r + e if G.BASE_PREFIX in x or 'P1051' in x or 'P1054' in x])

    def test_restore(self):
        t = json.load(open(T.TABLE, encoding='utf-8'))
        s = open(T.NET, encoding='utf-8').read()
        o = T.restore_net(s, t['callbacks'])
        self.assertEqual((T.shab(s.encode()), T.shab(o.encode())), (G.NET_SHA, t['documents'][T.NET]))
        self.assertRaises(AssertionError, T.restore_net, o, t['callbacks'])

    def test_bss_places(self):
        o = G.others39()
        self.assertEqual(len(o), 39)
        self.assertFalse([n for lo, hi, n in o if max(lo, G.BSS[0]) < min(hi, G.BSS[1])])

    def test_documents(self):
        self.assertTrue(G.documents_ok())


if __name__ == '__main__':
    unittest.main()
